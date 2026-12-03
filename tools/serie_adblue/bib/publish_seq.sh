#!/bin/bash
# Publică filmele în ordinea dată, câte unul: pornește rularea o singură dată, așteaptă să se termine, scrie linkul.
# ./publish_seq.sh 17 16 ... 1   -> publish.log
cd "$(dirname "$0")"; R=sabin-glitch/turbodoctor-reels; W=publica-biblioteca.yml
last() { gh run list --repo $R --workflow $W --limit 1 --json databaseId --jq '.[0].databaseId'; }
for n in "$@"; do
  prev=$(last)
  out=$(python3 bib.py $n 2>&1); rc=$(echo "$out" | awk '{print $2}')
  if [ "$rc" != "0" ]; then echo "#$n DISPATCH_FAIL $out" >> publish.log; echo STOP >> publish.log; exit 1; fi
  id=$prev; for i in $(seq 1 60); do sleep 4; id=$(last); [ "$id" != "$prev" ] && break; done
  [ "$id" = "$prev" ] && { echo "#$n NO_RUN_SEEN (nu repornesc)" >> publish.log; echo STOP >> publish.log; exit 1; }
  for i in $(seq 1 90); do st=$(gh run view $id --repo $R --json status,conclusion --jq '.status + " " + .conclusion'); [[ $st == completed* ]] && break; sleep 5; done
  link=$(gh run view $id --repo $R --log 2>/dev/null | grep -o 'PUBLICAT în bibliotecă: https://[^ ]*' | head -1 | sed 's/.*: //')
  echo "#$n run=$id $st $link" >> publish.log
done
echo ALLDONE >> publish.log
