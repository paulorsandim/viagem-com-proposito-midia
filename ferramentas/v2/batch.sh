set -e
run(){ d=$1; c=$2; name=$3
  python3 /home/claude/v2/render_v2.py /home/claude/$d $c
  cd /home/claude/$d
  python3 /home/claude/v2/closing_v2.py v2_$c.mp4 ig /home/claude/v2/out/$name-ig.mp4
  python3 /home/claude/v2/closing_v2.py v2_$c.mp4 yt /home/claude/v2/out/$name-yt.mp4
  cd /home/claude/v2; echo "DONE $name"; }
mkdir -p out
run pm2 pm2f 2026-12-04-pm-transferencia-bonus
run pariscuts pc2 2026-12-05-paris-barco-sena
run taagcuts c4 2026-12-07-taag-sem-check-in
run taagcuts c2 2026-12-08-taag-comida-de-bordo
run pariscuts pc3 2026-12-09-paris-21-anos-arco
run taagcuts c5 2026-12-11-taag-escala-luanda
run pm2 pm3 2026-12-12-pm-bonus-alto
run pm2 ok3 2026-12-13-okx-ordem-limitada
run pariscuts pc5 2026-12-15-paris-passe-navigo
run pm2 pm4f 2026-12-16-pm-cadastro-cartao
run taagcuts c3 2026-12-18-taag-assento-separado
run taagcuts c6 2026-12-01-taag-dreamliner
echo ALLDONE
