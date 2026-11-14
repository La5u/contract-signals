cd ~/.cache/contract-signals/romania-seap
for pair in \
 "Contracte-T1-2025.xlsx https://data.gov.ro/dataset/e0cf7ffc-1fa0-4ffb-a82f-c83981d81f21/resource/7344eeaf-c478-4f87-9669-c1bac3e521a8/download/datagov_raport_contracte_t1_2025.xlsx" \
 "Contracte-T2-2025.xlsx https://data.gov.ro/dataset/e0cf7ffc-1fa0-4ffb-a82f-c83981d81f21/resource/91947695-b315-4d72-b292-84bd57a9c72b/download/contracte-t2-2025.xlsx" \
 "Contracte-T3-2025.xlsx https://data.gov.ro/dataset/e0cf7ffc-1fa0-4ffb-a82f-c83981d81f21/resource/e2ef5a81-59ec-4789-9baa-fd175b217893/download/datagov-contracte-tiii-2025.xlsx" \
 "Contracte-T4-2025.xlsx https://data.gov.ro/dataset/e0cf7ffc-1fa0-4ffb-a82f-c83981d81f21/resource/a1936e88-7fc5-4ffc-af65-6f946e98a005/download/contracte-t_iv_2025.xlsx"; do
 set -- $pair
 [ -s 2025/$1 ] || curl -sfL --retry 3 --max-time 1800 -A contract-signals-label-research/1.0 -o 2025/$1 "$2" && echo ok 2025/$1 $(stat -c %s 2025/$1)
done
echo done
