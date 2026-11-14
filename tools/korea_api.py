"""Shared data.go.kr paging client; callers choose their service's request and quota policy."""
import json
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

KEY_FILE = Path.home() / '.config/contract-signals/data-go-kr.key'
API = 'https://apis.data.go.kr/1230000/'
ROWS = 999
QUOTA = 'LIMITED_NUMBER_OF_SERVICE_REQUESTS_EXCEEDS_ERROR'


OTHER_ERROR = re.compile(r'"resultCode"\s*:\s*"99"')   # g2b's "기타 에러": passes on a retry

class Quota(Exception):
    """A stop for today: either DailyQuota or CallLimit. Catch the subclass to tell the user which."""


class DailyQuota(Quota):
    """The server refused: the account's daily quota is spent (resets 00:00 KST)."""


class CallLimit(Quota):
    """Our own --max-calls for this run is used up; the server quota may be far from spent."""


class Client:
    def __init__(self, key, max_calls=None, *, base=API, url=None, key_param='ServiceKey', type_param='type',
                 rows=ROWS, default_rows=True, attempts=6, backoff=10, timeout=120, delay=None,
                 per_operation=False, quota_mode='raise', limit_message='{operation}', quota_message='{operation}',
                 retry_messages=False, unexpected='unexpected reply:', raw_errors=False, tolerant_body=False,
                 direct=True, pages_total=True):
        self.key, self.max_calls, self.delay = key, max_calls, delay
        self.base, self.url, self.key_param, self.type_param = base, url, key_param, type_param
        self.rows, self.default_rows = rows, default_rows
        self.attempts, self.backoff, self.timeout = attempts, backoff, timeout
        self.per_operation, self.quota_mode = per_operation, quota_mode
        self.limit_message, self.quota_message = limit_message, quota_message
        self.retry_messages, self.unexpected, self.raw_errors = retry_messages, unexpected, raw_errors
        self.tolerant_body, self.pages_total = tolerant_body, pages_total
        self.calls, self.spent, self.lock = {} if per_operation else 0, False, threading.Lock()
        self.refused = set()   # operations the server refused for quota
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({})) if direct else None

    def exhausted(self, operation):
        with self.lock:
            self.refused.add(operation)
            if self.quota_mode == 'operation':
                self.calls[operation] = self.max_calls
            elif self.quota_mode == 'spent':
                self.spent = True
        raise DailyQuota(self.quota_message.format(operation=operation))

    def get(self, operation, **params):
        """(totalCount, items) of one page; retries do not consume extra calls."""
        with self.lock:
            calls = self.calls.get(operation, 0) if self.per_operation else self.calls
            if self.spent or operation in self.refused:
                raise DailyQuota(self.quota_message.format(operation=operation))
            if self.max_calls is not None and calls >= self.max_calls:
                raise CallLimit(self.limit_message.format(operation=operation))
            if self.per_operation:
                self.calls[operation] = calls + 1
            else:
                self.calls += 1
        defaults = {self.key_param: self.key, self.type_param: 'json'}
        if self.default_rows:
            defaults['numOfRows'] = self.rows
        query = urllib.parse.urlencode(dict(**defaults, **params))
        url = self.url(operation) if self.url else f'{self.base}{operation}'
        for attempt in range(self.attempts):
            try:
                open_url = self.opener.open if self.opener is not None else urllib.request.urlopen
                body = open_url(f'{url}?{query}', timeout=self.timeout).read().decode('utf-8', 'replace')
                if OTHER_ERROR.search(body) and attempt < self.attempts - 1:
                    raise ConnectionError('resultCode 99 (기타 에러), a passing server fault')
                break
            except Exception as error:
                text = error.read().decode('utf-8', 'replace') if isinstance(error, urllib.error.HTTPError) else ''
                if QUOTA in text:   # a bare HTTP 429 is throttling, so retry
                    self.exhausted(operation)
                if attempt == self.attempts - 1:
                    raise SystemExit(f'{operation} {params}: {type(error).__name__}: {str(error).replace(self.key, "<KEY>")[:200]}')
                if self.retry_messages:
                    print(f'retry {attempt + 1}/{self.attempts - 1} {operation} {params}: {type(error).__name__}', file=sys.stderr, flush=True)
                time.sleep(min(300, self.backoff * 2 ** attempt))
        if self.delay is not None:
            time.sleep(self.delay)
        if QUOTA in body:
            self.exhausted(operation)
        if self.raw_errors:
            response = json.loads(body).get('response')
            if not response or response['header']['resultCode'] != '00':
                raise SystemExit(f'{operation} {params}: {body.replace(self.key, "<KEY>")[:300]}')
        else:
            try:
                response = json.loads(body)['response']
            except (ValueError, KeyError):
                raise SystemExit(f'{operation} {params}: {self.unexpected} {body.replace(self.key, "<KEY>")[:300]}')
            if response['header']['resultCode'] != '00':
                raise SystemExit(f'{operation} {params}: {response["header"]}')
        body = (response.get('body') or {}) if self.tolerant_body else response['body']
        items = body.get('items') or []
        if isinstance(items, dict):
            items = items.get('item', [])
        return int(body.get('totalCount') or 0), items if isinstance(items, list) else [items]

    def all_pages(self, operation, **params):
        def page(n):
            if self.default_rows:
                return self.get(operation, pageNo=n, **params)
            return self.get(operation, pageNo=n, numOfRows=self.rows, **params)
        total, rows = page(1)
        for n in range(2, -(-total // self.rows) + 1):
            rows += page(n)[1]
        return (total, rows) if self.pages_total else rows
