# Qwen3.8 Flash Next GSQ-RCO IQ3_XXS en Strata (`qwen3.8-flash-next-gsq-rco`)

Qwen3.8 Flash Next (MoE de 512 expertos por capa en 48 capas, 10 activos por token; contexto nativo 262.144) en la
cuantización GSQ-RCO `IQ3_XXS` de ISTA-DASLab. Servido por [Strata](https://github.com/Niko1221/Strata), no por
llama.cpp. Solo texto. Runtime **Strata 0.2.29** (compartido con Qwen4-35B-A3B; instalación del runtime en
[README.md](../README.md#instalación-del-runtime-strata-0229-compartido)). Los comandos de este documento usan
`$llm` con la raíz de [config/setup.json](../config/setup.json) (`D:\LLM` por defecto; ver [Otra unidad de
instalación](../README.md#otra-unidad-de-instalación)).

## Estado de verificación

Este modelo se preparó y se usó con Strata 0.2.18 a 0.2.23; su último runtime fue 0.2.23 (Terminal y motor
0.1.70). Aquí se sirve con 0.2.29 para compartir runtime con Qwen4, lo que cambia el motor a `strata-engine`
0.1.73. **Sobre 0.2.29 no se ha hecho ninguna comprobación**: ni `strata install`, ni `serve --plan`, ni un
arranque, ni una medición.

- Los dos JSON de referencia son los que escribió `strata install` de 0.2.23, con las rutas del runtime cambiadas
  a mano a `0.2.29` y `terminal\0.1.77`. `strata install` de 0.2.29 puede escribir otros argumentos o claves (en
  Qwen4 añade `state_epoch` y `ui_thinking_written`).
- Comprobado sin ejecutar nada: el archivo del Terminal 0.1.77 contiene `data\expert-profile.bin`, la ruta
  `--expert-profile` de los JSON, y `tools\iq_pack.py`; el feed de 0.2.29 ofrece el motor 0.1.73 y el pack del
  borrador con los hashes de este documento.
- Las cifras de [Memoria y rendimiento](#memoria-y-rendimiento-64-gb-de-ram-16-gb-de-vram) son de Strata 0.2.18 a
  0.2.20. Con otra versión, 0.2.21, este modelo no pasó de 65–70 tok/s donde 0.2.20 daba más de 100: no des por
  hecho el rendimiento del motor 0.1.73.
- Antes de usarlo: sigue [Validación](#validación) entera y compara la velocidad con las cifras de abajo. Si el
  plan falla o el rendimiento cae, informa al usuario; volver a un runtime 0.2.23 propio para este modelo es una
  decisión suya.

## Procedencia

| Artefacto | Dato |
| --- | --- |
| Repositorio | [ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF](https://huggingface.co/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF), revisión `ed59f92082b1e93c0e96d60a8b11aab089b52f09` |
| Shard 1 (pesos) | `IQ3_XXS/Qwen3.8-Flash-Next-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf`, 47.039.860.096 bytes, SHA-256 `219ea929900dfa9ef091f3aa473fdba6874b65fcb36526d7d851ac9e95856d15` |
| Shard 2 (tabla n-gram) | `IQ3_XXS/Qwen3.8-Flash-Next-GSQ-RCO-IQ3_XXS-00002-of-00002.gguf`, 28.800.138.432 bytes, SHA-256 `316b46f3a2dbd68c900f43136ab9449f9dcc3725dfd8c794847c204bc161e113` |
| Licencia | La tarjeta declara Apache 2.0 y dice que los pesos heredan la del modelo base (Qwen3.8 Flash Next) |
| Motor | Componente `strata-engine` de Strata 0.2.29. El feed de la release fija el build `0.1.73-windows-x86_64-cuda-cuda13` (513.439.435 bytes, SHA-256 `565f9ef08481ea807edc19f9ea6f9b30356758089c0eb2bf6265e84c3379b186`); registra la versión que quede instalada |

SHA-256 y tamaños son los LFS de la API de Hugging Face en esa revisión, verificados el 2026-12-09.

## Pesos: descarga y verificación

Descarga los dos shards a `D:\LLM\models\qwen3.8-flash-next-gsq-rco\IQ3_XXS\` (curl reanuda y sigue la redirección
de la CDN):

```powershell
$llm = 'D:\LLM'   # deployment root: change this line if installing on another drive
$dir = "$llm\models\qwen3.8-flash-next-gsq-rco\IQ3_XXS"
New-Item -ItemType Directory -Path $dir -Force | Out-Null
curl.exe --location --fail --retry 3 --continue-at - `
  --output "$dir\Qwen3.8-Flash-Next-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf" `
  "https://huggingface.co/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF/resolve/ed59f92082b1e93c0e96d60a8b11aab089b52f09/IQ3_XXS/Qwen3.8-Flash-Next-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf"
curl.exe --location --fail --retry 3 --continue-at - `
  --output "$dir\Qwen3.8-Flash-Next-GSQ-RCO-IQ3_XXS-00002-of-00002.gguf" `
  "https://huggingface.co/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF/resolve/ed59f92082b1e93c0e96d60a8b11aab089b52f09/IQ3_XXS/Qwen3.8-Flash-Next-GSQ-RCO-IQ3_XXS-00002-of-00002.gguf"
```

Comprueba tamaño y SHA-256 de cada archivo antes de instalar (tabla de Procedencia):

```powershell
(Get-Item "$dir\Qwen3.8-Flash-Next-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf").Length
(Get-FileHash "$dir\Qwen3.8-Flash-Next-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf" -Algorithm SHA256).Hash.ToLowerInvariant()
```

## Preparación con Strata

Con el runtime 0.2.29 instalado ([README.md](../README.md#instalación-del-runtime-strata-0229-compartido)):

```powershell
$llm = 'D:\LLM'
$strata = "$llm\runtimes\strata\0.2.29\strata.cmd"
$feed = 'https://github.com/Niko1221/Strata/releases/download/v0.2.29'

# Main engine (strata-engine). --no-control keeps the Terminal at 0.1.77: the feed offers Control 0.1.78.
& $strata update --yes --no-control --feed $feed

& $strata install --family qwen --model IQ3_XXS `
  --gguf-dir "$llm\models\qwen3.8-flash-next-gsq-rco\IQ3_XXS" `
  --data-dir "$llm\models\qwen3.8-flash-next-gsq-rco\strata-data" `
  --context 131072 --vision no --host 0.0.0.0 --port 8080 `
  --no-browser --drafter dflash2 --yes --no-start --feed $feed
```

- `update --yes --no-control`: la orden con la que se instaló el motor `strata-engine` en 0.2.23. Comprueba
  después que en `appdata\Local\Strata\terminal\` siguen solo `0.1.77` y `current`, y qué versión del motor quedó
  en `appdata\Local\Strata\components\` (el feed fija 0.1.73).
- `--feed`: fija el feed de v0.2.29 en la preparación, como en la de Qwen4, para que no dependa del feed que
  Strata resuelva por defecto.
- `--gguf-dir`: el instalador toma los ficheros de la carpeta (shard 1 como modelo nativo y shard 2 como tabla
  n-gram).
- El instalador prepara el paquete `strata-data\packs\iq3_xxs` (índice de tensores y tokenizador; los expertos se
  leen de los GGUF) y escribe la configuración de ejecución
  `appdata\Local\Strata\install\strata-iq3_xxs.json`. Comprueba qué escribió: es la base de los perfiles.
- `--drafter dflash2`: eliges el borrador DFlash2 en la preparación.

## Borrador DFlash2

- El feed de Strata 0.2.29 sirve los paquetes del borrador en la sección `drafters`. Para backend CUDA es
  `qwen3.8-flash-next-dflash2.strata1.q4_0-selq4.pack` (339.694.592 bytes, SHA-256
  `4df2e5ab2b47c064afbe662e16e4f06569877125c2d0e2123a4ac755266c664c`), publicado en el
  [release v0.2.16](https://github.com/Niko1221/Strata/releases/tag/v0.2.16); su base es
  `incoai/Qwen3.8-Flash-Next-DFlash2` en la revisión `a22a1744e85c17364dcc54a6a420af7135d4c7f6`.
- Se obtiene con la preparación (`--drafter dflash2`) o con `strata drafting fetch`. Si no apareciera en
  `strata-data\dflash2\`, descarga el pack del release v0.2.16 a esa carpeta y comprueba su SHA-256.
- El servidor encuentra el paquete desde la ruta `--pack` del JSON. El vocabulario de borrador es `latin` (el del
  idioma del equipo).
- Los JSON conservan `--mtp` apuntando a `strata-data\mtp\rt`, una carpeta que no existe: el servidor retira ese
  argumento al usar DFlash2. La capa MTP (~5 GB) no se descarga.

## Perfiles

| Lanzador | Contexto | Modelo en la API (`model_name`) | Puerto |
| --- | ---: | --- | --- |
| `text-131k.cmd` | 131.072 | `qwen3.8-flash-next-gsq-rco-131k` | `0.0.0.0:8080` |
| `text-262k.cmd` | 262.144 (nativo) | `qwen3.8-flash-next-gsq-rco-262k` | `0.0.0.0:8080` |

`262k` es el contexto nativo.

- **Derivación**: cada JSON es una copia del `strata-iq3_xxs.json` que escribe el instalador, con `model_name` y
  `log` cambiados por contexto, `--max-context` ajustado (262.144 en `args` y `args_written`) y
  `--vram-reserve-mib 1536` añadido **solo en `args`**: Strata trata las diferencias entre `args` y
  `args_written` como opciones propias y no las pisa al reinstalar.
- **Ficheros de referencia**: [profiles/qwen3.8-flash-next-gsq-rco/](../profiles/qwen3.8-flash-next-gsq-rco/)
  (2 lanzadores + 2 JSON). Copia cada par a `<raíz>\strata\scripts\models\qwen3.8-flash-next-gsq-rco\` con el
  mismo nombre (raíz y perfiles habilitados: `config/setup.json`).
- **Por confirmar en el equipo destino**: los JSON de referencia vienen de 0.2.23 con las rutas cambiadas (ver
  [Estado de verificación](#estado-de-verificación)). Compara cada uno con el `strata-iq3_xxs.json` que escriba
  `strata install` de 0.2.29: si difiere en algo más que `model_name`, `log`, `--max-context` y la reserva de
  VRAM, parte del JSON del instalador y aplícale la derivación de arriba.
- **Argumentos efectivos del motor**: `--pack packs\iq3_xxs`, `--native` shard 1, `--ple-gguf` shard 2,
  `--expert-cache auto`, `--prefill auto`, `--kv int8`, `--kv-resident 32768`, `--spec 4 --spec-min-p 0.5` y la
  reserva de VRAM. El servidor añade el borrador (`--draft dflash2` con la ventana `--spec` y `--draft-conf` que
  resuelva, y el vocabulario `latin`); el plan de `serve --plan` los muestra. Con 0.2.23 resolvía
  `--spec 8 --draft-conf 0.7` a 131K y `--spec 6 --draft-conf 0.8` a 262K; con 0.2.29 no se ha comprobado.
- Muestreo y razonamiento: los predeterminados del servidor; en los clientes, `reasoning_effort` `none`, `low`,
  `medium` o `high`, sin presupuesto.

## Validación

1. Integridad de los dos shards (tamaño y SHA-256 de la tabla de Procedencia).
2. `strata install` con salida 0; el paquete y el borrador existen en `strata-data\`.
3. Plan sin cargar el modelo, por perfil:

```powershell
$llm = 'D:\LLM'
& "$llm\runtimes\strata\0.2.29\strata.cmd" serve --profile "$llm\strata\scripts\models\qwen3.8-flash-next-gsq-rco\text-131k.json" --host 0.0.0.0 --port 8080 --plan
```

   Espera: `--max-context` del perfil, `model_name` correcto, borrador DFlash2, `--vram-reserve-mib 1536`,
   host y puerto.
4. Arranque (solo con permiso del usuario): `text-131k.cmd`; el terminal queda vinculado y muestra carga,
   procesamiento y velocidad en tiempo real; parada con `Ctrl+C`.
5. Con el servidor arriba: `http://localhost:8080/health` y `http://localhost:8080/v1/models` (lista el
   `model_name` del perfil). El log va a `D:\LLM\logs\strata\qwen3.8-flash-next-gsq-rco-<ctx>.log`.

## Memoria y rendimiento (64 GB de RAM, 16 GB de VRAM)

Cifras de logs de sesiones reales con Strata 0.2.18 a 0.2.20 (motores 0.1.64 a 0.1.66); no son un benchmark
controlado ni son del motor 0.1.73 de este runtime.

- A 131K: unos 43 GB de expertos en RAM fija, ~1,55 GiB de KV y ~1,28 GiB de caché de conversaciones; quedaban
  ~7 GiB de RAM disponibles. Strata recomienda 128K como máximo con 64 GB de RAM.
- 262K: estimación de ~3,1 GiB de KV en RAM fija, la misma VRAM.
- La caché de expertos toma la VRAM libre; Strata sugiere una reserva de 1.059 a 1.664 MiB. Con
  `--vram-reserve-mib 1536` la VRAM libre al empezar cada petición quedó entre 862 y 1.052 MiB y desapareció el
  escalón de velocidad que aparecía con la VRAM agotada.
- Generación observada: 100–169 tok/s con prompts de 11–47K; cae con el contexto porque pasado el KV que cabe en
  VRAM (ventana de 32.768 tokens) el motor lee KV de RAM; aceptación de borradores del 65 al 89 %.
- El instalador avisa de que el archivo de paginación es de ~3,9 GB y crece a demanda, y recomienda uno fijo de
  64 GB si el modelo no arranca o usa menos VRAM (Strata issue #60). No se cambió.
- La placa trabaja por PCIe 4.0 x16 (no admite 5.0).

## Limitaciones conocidas

- Sin verificar sobre Strata 0.2.29: ver [Estado de verificación](#estado-de-verificación).
- Las rutas de los JSON son absolutas; los ficheros de referencia usan `D:\LLM`. Si instalas en otra unidad,
  reescribe el prefijo según [Otra unidad de instalación](../README.md#otra-unidad-de-instalación) y vuelve a
  validar con `serve --plan`.
- Sin calibración propia bajo carga: solo `serve --plan`. El usuario prueba el modelo desde su cliente.
- El perfil de 262K no se ha verificado bajo carga con prompts por encima de 205K: comprueba la RAM disponible
  con esos prompts al usarlo.