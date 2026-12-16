// Keep the explorer's language and theme handlers as the single source of state.
(() => {
  const bar = document.querySelector('.topbar-actions');
  const theme = bar.querySelector('#theme');
  const current = document.documentElement.lang;
  const [moreLabel, follow, light, dark] = ({
    fr:['Autres options','Thème du système','Passer au thème clair','Passer au thème sombre'],
    es:['Más opciones','Tema del sistema','Usar tema claro','Usar tema oscuro'],
    ko:['더 보기','시스템 테마','밝은 테마로 변경','어두운 테마로 변경']
  })[current] || ['More options','Use system theme','Switch to light mode','Switch to dark mode'];
  const button = (id, label) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.id = id;
    b.setAttribute('data-no-i18n','');
    b.title = label;
    b.setAttribute('aria-label', label);
    return b;
  };
  const icon = content => '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">'+content+'</svg>';
  const system = matchMedia('(prefers-color-scheme: dark)');
  const toggle = button('toggle-theme', '');
  const auto = button('system-theme', follow);
  auto.textContent = follow;
  const isDark = () => theme.value === 'auto' ? system.matches : theme.value === 'dark';
  function paint() {
    toggle.title = isDark() ? light : dark;
    toggle.setAttribute('aria-label',toggle.title);
    toggle.innerHTML = icon(isDark()
      ? '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>'
      : '<path d="M20.5 14A9 9 0 0 1 10 3.5 9 9 0 1 0 20.5 14Z"/>');
    auto.setAttribute('aria-pressed',theme.value === 'auto');
  }
  function change(select, value) {
    select.value = value;
    select.dispatchEvent(new Event('change', {bubbles:true}));
  }
  toggle.onclick = () => change(theme, isDark() ? 'light' : 'dark');
  auto.onclick = () => change(theme, 'auto');
  theme.addEventListener('change', paint);
  system.addEventListener('change', paint);
  paint();

  const more = button('more-actions',moreLabel);
  more.innerHTML = icon('<path d="M5 12h.01M12 12h.01M19 12h.01" stroke-width="3.3"/>');
  const menu = document.createElement('div');
  menu.id = 'extra-actions';
  menu.hidden = true;
  more.setAttribute('aria-controls',menu.id);
  function show(open) {
    menu.hidden = !open;
    more.setAttribute('aria-expanded', open);
  }
  show(false);
  more.onclick = () => show(menu.hidden);
  menu.append(bar.querySelector('#open-import'),bar.querySelector('#help-button'),auto);
  menu.addEventListener('click', e => {
    if (e.target.closest('button')) { show(false); more.focus(); }
  },true);
  document.addEventListener('click', e => {
    if (!more.contains(e.target) && !menu.contains(e.target)) show(false);
  });
  document.addEventListener('focusin', e => {
    if (!bar.contains(e.target)) show(false);
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && !menu.hidden) {
      e.stopPropagation();
      show(false);
      more.focus();
    }
  }, true);

  bar.append(toggle, more, menu);
})();
