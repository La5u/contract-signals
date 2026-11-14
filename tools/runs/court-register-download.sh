#!/bin/bash
# Resumable download worker for the court register's yearly metadata exports.
# Run several copies: each claims the next unfinished year with a mkdir lock.
cd ~/.cache/contract-signals/court-register/zips || exit 1
while read -r year url; do
  [ -e "done_$year" ] && continue
  mkdir "lock_$year" 2>/dev/null || continue
  for attempt in $(seq 1 20); do
    curl -s -L --retry 3 -C - -o "edrsr_data_$year.zip" "$url"
    if unzip -tq "edrsr_data_$year.zip" >/dev/null 2>&1; then
      touch "done_$year"; echo "$year ok $(stat -c %s "edrsr_data_$year.zip")"; break
    fi
    echo "$year attempt $attempt incomplete $(stat -c %s "edrsr_data_$year.zip" 2>/dev/null)"; sleep 10
  done
  [ -e "done_$year" ] || echo "$year FAILED"
  rmdir "lock_$year"
done <<'LIST'
2026 https://data.gov.ua/dataset/16ab7f06-7414-405f-8354-0a492475272d/resource/b1a4ac1c-b17a-4988-8e6d-dedae8b2dd63/download/edrsr_data_2026.zip
2025 https://data.gov.ua/dataset/2a95ae17-ed46-42ae-ad66-dd9b7a727bb7/resource/9f19ad2b-000f-4176-b283-95e399ad8e5e/download/edrsr_data_2025.zip
2024 https://data.gov.ua/dataset/1a6b5c08-0879-4387-8878-ac0027494274/resource/d3427d17-3fe4-4675-9a09-5274cd3476dc/download/edrsr_data_2024.zip
2023 https://data.gov.ua/dataset/e0f2c66a-f773-442e-afcd-569be6a36c82/resource/eda19e26-6a9f-4ee7-bf9f-e8577a2f0814/download/edrsr_data_2023.zip
2022 https://data.gov.ua/dataset/42c195b3-b915-4000-934a-7741825d1812/resource/57e98c05-4426-41a0-86e7-e04cfe8f6a8c/download/edrsr_data_2022.zip
2021 https://data.gov.ua/dataset/bcffb3ae-8e4f-4443-8058-d525257ab69e/resource/d26fc705-6744-4c15-87cc-2ce472091101/download/edrsr_data_2021.zip
2020 https://data.gov.ua/dataset/83f1292d-43c9-43b8-8f89-aa2f3d14fd3a/resource/d89cd4cf-4705-4700-ba00-69a249ed9894/download/edrsr_data_2020.zip
2019 https://data.gov.ua/dataset/1c13f2f1-8bc4-41d4-81dc-ea4527fa73de/resource/c0985958-1fa9-435e-973b-a4863a8be027/download/edrsr_data_2019.zip
2018 https://data.gov.ua/dataset/d2c2af31-cc4e-4a85-9f35-be4dba2354c2/resource/ed9575f6-8041-4581-8622-2fba792ee8ce/download/edrsr_data_2018.zip
2017 https://data.gov.ua/dataset/61641ded-48f4-4995-a759-4c3bb96d9ab9/resource/f227a599-08f3-471e-a621-afa3d292b7ed/download/edrsr_data_2017.zip
LIST
echo worker finished
