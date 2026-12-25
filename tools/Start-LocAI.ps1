$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
$model=Join-Path $root 'models\Qwen3-8B-Q4_K_M.gguf'
if (!(Test-Path -LiteralPath $model)) {throw 'Model bulunamadi'}
$exe=Join-Path $root 'runtime\b13700\llama-server.exe'
& $exe -m $model --alias LocAI --offline --host 127.0.0.1 --port 8080 -c 4096 -np 1 -ngl 99 -fa on -ctk q8_0 -ctv q8_0 --reasoning off --no-agent --no-ui-mcp-proxy --cors-origins http://127.0.0.1:8080


