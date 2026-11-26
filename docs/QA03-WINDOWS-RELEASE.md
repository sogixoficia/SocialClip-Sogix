# SocialClip Sogix — QA-03 / Windows release checklist

Status em 26/11/2026: **candidato validado localmente, distribuicao publica BLOQUEADA**.
Codigo: branch `fix/qa03-clip-duration`, commit `6da6c3b`. Proxima versao proposta: `0.15.2` (ainda nao criada).

## Materiais e dependencias

| Item | Uso | Situacao |
| --- | --- | --- |
| Windows 10/11 x64 | Compilar e testar GUI/CLI | Windows 11 QA disponivel |
| Python 3.12 + `requirements.txt` | PyQt5, yt-dlp, curl_cffi e motor do app | Disponivel |
| `pytest`, `pyinstaller`, `imageio-ffmpeg` | Testes, executaveis e FFmpeg portatil | Disponivel em QA |
| FFmpeg 9.0.2 (embutido) | Recorte, conversao, H.264/AAC | PASS no binario QA |
| Deno x64 (SHA-256 validado) | Runtime JS para yt-dlp sem Node externo | PASS no binario QA |
| **FFprobe portatil** | Duracao real, codec e resolucao | **PENDENTE no pacote** |
| Runner `windows-latest` + GitHub Actions | Build reproduzivel e artefatos | Pipeline existente |
| VM Windows limpa x64, sem FFmpeg/Node/Python | Homologacao independente de dependencias locais | **PENDENTE** |
| Links publicos de TikTok/Instagram/YouTube autorizados | Smoke de recorte de 3 s | PASS em QA local |
| SHA-256 de cada `.exe` e rollback de `v0.15.1` | Integridade e retorno seguro | SHA QA gerado; release anterior preservado |

## Evidencia QA local

- `python -m pytest -q`: **768 passed** no codigo do commit `6da6c3b`.
- GUI isolada `SocialClip-Sogix-Windows-QA03.exe`: janela abriu e respondeu.
- CLI empacotado: `doctor --json` detectou FFmpeg interno 9.0.2, Deno interno e yt-dlp 2026.11.23 com `PATH` externo reduzido.
- CLI real: TikTok 3.133333 s, Instagram 3.009292 s, YouTube 3.018594 s; os tres retornaram `status=ok` e `duration_seconds=3`.
- YouTube longo (316 s): recorte completo em aproximadamente 14 s, sem travamento.
- Binarios QA em `D:\SocialClipQA\qa03-clean\`; usuario original e release `sogix-v0.15.1` preservados.

## Gates obrigatorios antes de publicar `sogix-v0.15.2`

- [ ] Empacotar FFprobe, ou implementar medicao equivalente sem binario externo; verificar duracao real em ambiente sem FFprobe instalado.
- [ ] Atualizar `core.version` para `0.15.2` e conferir que a tag corresponde a versao exigida por `.github/workflows/release.yml`.
- [ ] Executar suite completa e build GUI + CLI no GitHub Actions Windows; registrar hashes.
- [ ] Copiar apenas artefatos publicados para VM Windows limpa, confirmar janela, `doctor`, recorte TikTok/Instagram/YouTube, audio/video e ausencia de travamento.
- [ ] Conferir SmartScreen/antivirus e documentar comportamento de executavel nao assinado (se aplicavel).
- [ ] Somente apos PASS integral: criar tag/release versionado; manter `sogix-v0.15.1` para rollback.

**Risco:** recortes YouTube baixam o arquivo completo antes do corte local, aumentando consumo de rede para videos longos. Sem FFprobe, `duration_seconds` usa o intervalo solicitado como fallback, que pode diferir da duracao fisica proxima do final da midia. QA local nao substitui uma VM realmente limpa.
