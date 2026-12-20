# Ventana visible de la comparativa. Reanudable: no repite lo ya hecho.
param([ValidateSet('gpt','locales')][string]$Que)
[Console]::OutputEncoding = $OutputEncoding = [Text.Encoding]::UTF8
Set-Location $PSScriptRoot
if ($Que -eq 'gpt') {
    $titulo = 'GPT-6.2-Sol con Codex'; $registro = 'codex.log'
    $orden = @('practicas.py', 'gpt-6.2-sol')
} else {
    $titulo = 'Modelos locales (Colibri y Ollama)'; $registro = 'orquestar.log'
    $orden = @('orquestar.py', 'qwen3-8b', 'inkling2-mini', 'gemma4-12b', 'qwen3-coder-30b', 'qwen38-flash-next-iq2xs')
}
$Host.UI.RawUI.WindowTitle = "Comparativa: $titulo"
Write-Host "COMPARATIVA DE MODELOS - $titulo" -ForegroundColor Cyan
Write-Host 'Practicas 1 a 8 de los tres equipos. Cada linea con hora es una llamada al modelo.'
Write-Host 'NO CIERRES esta ventana: si se cierra, se para. Puedes minimizarla. Lo hecho queda guardado.' -ForegroundColor Yellow
python -X utf8 @orden 2>&1 | ForEach-Object { "$_" } | Tee-Object -FilePath $registro -Append
Write-Host 'Proceso terminado. Ya puedes cerrar esta ventana.' -ForegroundColor Green
