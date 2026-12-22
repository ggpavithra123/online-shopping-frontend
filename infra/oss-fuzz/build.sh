#!/bin/bash -eu
# Packages JS fuzz targets and runtime dependencies into $OUT
npm ci --omit=dev --no-audit --no-fund

cp -r src "$OUT/"
if [ -d node_modules ]; then
  cp -r node_modules "$OUT/"
fi

for fuzzer in fuzz/*_fuzzer.js; do
  fuzzer_basename=$(basename -s .js "$fuzzer")
  cp "$fuzzer" "$OUT/${fuzzer_basename}.js"

  cat > "$OUT/$fuzzer_basename" <<EOF
#!/bin/sh
exec node "$OUT/${fuzzer_basename}.js" "\$@"
EOF
  chmod +x "$OUT/$fuzzer_basename"
done
