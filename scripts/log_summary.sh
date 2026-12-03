LOG_FILE="${1:-/var/log/nginx/access.log}"

if [ ! -f "$LOG_FILE" ]; then
    echo "ファイルが見つかりません: $LOG_FILE" >&2
    exit 1
fi

echo "=== ステータスコード集計 ==="
awk '{print $9}' "$LOG_FILE" | sort | uniq -c | sort -rn