P="$1"; cd "$P/stock_pexels"
one(){ c=$1; id=$2; f="${c}_${id}.mp4"; [ -s "$f" ] && return; curl -sL --retry 4 --retry-delay 10 --connect-timeout 20 --max-time 600 -o "$f.part" "https://www.pexels.com/download/video/$id/" && mv "$f.part" "$f" && d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f") && echo "${c}_${id} $d" >> "$P/render/durations.txt" && echo "ok $f $d" || echo "FAIL $f"; }
export -f one; export P
cat "$P/pexels_list2.txt" | xargs -P 4 -n 2 bash -c 'one "$0" "$1"'
echo DONE
