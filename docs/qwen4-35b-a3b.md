# Qwen4-35B-A3B GSQ-RCO IQ3_XXS en Strata (`qwen4-35b-a3b-gsq-rco-strata`)

Qwen4-35B-A3B (MoE de 10.240 expertos; 40 bloques de transformer más el bloque MTP `blk.40`; contexto nativo
1.048.576) en el GGUF GSQ-RCO `IQ3_XXS` (3,25 bits por peso) de ISTA-DASLab, servido por
[Strata](https://github.com/Niko1221/Strata) con el motor `strata-q4-lite`. Texto y visión. Runtime **Strata
0.2.29** (compartido con Qwen3.8 Flash Next; instalación del runtime en
[README.md](../README.md#instalación-del-runtime-strata-0229-compartido)). Los comandos de este documento usan
`$llm` con la raíz de [config/setup.json](../config/setup.json) (`D:\LLM` por defecto; ver [Otra unidad de
instalación](../README.md#otra-unidad-de-instalación)).

## Publicación y cuantización

- **Repositorio**: [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF),
  revisión `44ffdcf79f095f919c39039aec829d7591813fe9`. Licencia Apache 2.0, heredada de `Qwen/Qwen4-35B-A3B`.
- **Método GSQ-RCO**: cada tensor tiene su propio tipo; GSQ cuantiza cada tensor y RCO elige el tipo bajo un
  presupuesto de tamaño. Los expertos enrutados van de IQ1_M a IQ3_S; la atención y la cabeza de salida de IQ4_XS
  a Q6_K; el embedding de tokens es BF16.
- **MTP de 2026-12-07**: Qwen reemplazó los pesos MTP de Qwen4-35B-A3B (`Qwen/Qwen4-35B-A3B` commit `e45bb95`); los
  pesos principales no cambiaron. ISTA-DASLab recompiló sus archivos el mismo día y esta revisión lleva la nueva
  capa en `blk.40` (Q4_K, 0,49 GB). Strata 0.1.77 fija este archivo (SHA-256 `6c9edd5e...`), así que su instalador
  no avisa; las notas de la release dan +7 a +10 % por la nueva capa en los builds GSQ-RCO (dato publicado, no
  medido aquí).
- **Contexto**: 1.048.576 tokens, nativo: el GGUF lo declara (`qwen4exp.context_length`) y el `config.json` de Qwen
  tiene el mismo `max_position_embeddings`, sin escalado de posiciones.

| Fichero | Tamaño (bytes) | SHA-256 | Fuente |
| --- | ---: | --- | --- |
| `Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf` | 15.537.914.144 | `6c9edd5ee7913f23bb57160408b0f9c7acf9d92354b84dcaba7bdbc0a0e5b033` | ISTA-DASLab, `44ffdcf7` |
| `Qwen4-35B-A3B-ngram-Q8_0.gguf` (remoto `ngram/`) | 21.760.487.616 | `537fac733dd303202d4d13e517fd27eb0726b4e6452a45ae6540fa5db067ba0e` | ISTA-DASLab, `44ffdcf7` |
| `mmproj-BF16.gguf` | 902.822.144 | `db3ccef727493272bd338ca87a3e186caaf5fe442118de1c561f7e07ac15a70e` | `unsloth/Qwen4-35B-A3B-GGUF`, `85a51187` |

Hashes LFS de la API de Hugging Face en esas revisiones, verificados el 2026-12-09.

- **Tabla n-gram (PLE)**: es el segundo fichero del build y es la misma para todos los tamaños GSQ-RCO. Se usa Q8_0
  (21,76 GB): es la tabla con la que el Control de Strata empareja estos builds, y los mismos bytes que el shard 2
  del `UD-Q6_K_XL` de Unsloth. La tarjeta recomienda BF16 (40,96 GB), que el motor también lee. Los perfiles leen la
  tabla desde el SSD (`--ple-io direct`), así que su tamaño no cuesta VRAM ni RAM.
- **Proyector**: el `mmproj-BF16.gguf` de Unsloth, el que el Control de Strata empareja con los builds GSQ-RCO;
  `strata-vision` lo lee en la CPU. ISTA-DASLab publica su propio proyector BF16
  (`mmproj-Qwen4-35B-A3B-BF16.gguf`); si ambos contienen los mismos tensores no se ha comprobado.

## Pesos: descarga y verificación

Descarga los tres ficheros a `D:\LLM\models\qwen4-35b-a3b-gsq-rco\`, todos en la raíz de esa carpeta: la tabla
n-gram está en `ngram/` en el repositorio, pero se guarda junto al modelo (curl reanuda y sigue la redirección de
la CDN):

```powershell
$llm = 'D:\LLM'   # deployment root: change this line if installing on another drive
$dir = "$llm\models\qwen4-35b-a3b-gsq-rco"
New-Item -ItemType Directory -Path $dir -Force | Out-Null
$ista = 'https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/resolve/44ffdcf79f095f919c39039aec829d7591813fe9'
$unsloth = 'https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/85a51187d937d87d799be9a10fa30732ee31432c'
curl.exe --location --fail --retry 3 --continue-at - `
  --output "$dir\Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf" `
  "$ista/Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf"
curl.exe --location --fail --retry 3 --continue-at - `
  --output "$dir\Qwen4-35B-A3B-ngram-Q8_0.gguf" `
  "$ista/ngram/Qwen4-35B-A3B-ngram-Q8_0.gguf"
curl.exe --location --fail --retry 3 --continue-at - `
  --output "$dir\mmproj-BF16.gguf" `
  "$unsloth/mmproj-BF16.gguf"
```

Comprueba tamaño y SHA-256 de cada fichero antes de instalar (tabla de Publicación):

```powershell
Get-ChildItem $dir -Filter *.gguf | ForEach-Object {
  '{0}  {1}  {2}' -f $_.Name, $_.Length, (Get-FileHash $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
}
```

## Preparación con Strata

Con el runtime 0.2.29 instalado ([README.md](../README.md#instalación-del-runtime-strata-0229-compartido)):

```powershell
$llm = 'D:\LLM'
& "$llm\runtimes\strata\0.2.29\strata.cmd" install --family qwen4-35b-a3b --model GSQ-RCO-IQ3_XXS `
  --gguf-dir "$llm\models\qwen4-35b-a3b-gsq-rco" --prepared-beside-files `
  --data-dir "$llm\models\qwen4-35b-a3b-gsq-rco\strata-data" `
  --context 1048576 --vision yes --host 0.0.0.0 --port 8080 --no-browser --yes --no-start `
  --feed https://github.com/Niko1221/Strata/releases/download/v0.2.29
```

- `--gguf-dir`: el instalador toma los ficheros de la carpeta; encuentra la tabla n-gram bajo el nombre de
  ISTA-DASLab y el proyector, y escribe junto a ellos los ficheros preparados. Una instalación sobre una carpeta
  que ya los tiene los reutiliza todos y no cambia ninguno.
- La instalación trae el componente `strata-q4-lite` 0.1.77 (`windows-x86_64-cuda-cuda13`, pin del feed, SHA-256
  `01fadbf3d2e33d00c9a1be936c80a99563525a59e82b1d6fd6141341fc52b808`).
- Escribe la configuración de ejecución
  `appdata\Local\Strata\install\strata-qwen4-35b-a3b-gsq-rco-iq3_xxs.json`: es la base de los perfiles.

### Ficheros preparados (escritos por `strata install`)

En `D:\LLM\models\qwen4-35b-a3b-gsq-rco\`:

- `trunk40-GSQ-RCO-IQ3_XXS.gguf` (15,05 GB): la vista de 40 bloques, sin el bloque MTP.
- `strata-data\packs\qwen4-35b-a3b-gsq-rco-iq3_xxs\` (1,87 GB): 231 tensores servidos de forma nativa y el
  tokenizador.
- `expert-profile-40x256.bin`: el perfil uniforme de expertos.
- `mtp-rt-blk40\` (0,52 GB): el borrador MTP, empaquetado desde `blk.40` del archivo del modelo tal cual (Q4_K).
  **Se conserva en disco y ningún perfil lo usa**; no lo borres. Si el archivo se sustituye por otro con otros
  pesos MTP, empaquetarlo de nuevo con la herramienta del Terminal:
  `python tools\qwen4_mtp_rt.py --gguf <archivo del modelo> --out mtp-rt-blk40 --experts native` y copia el
  `data\draft_vocab.bin` del Terminal dentro.
- `strata-data\dflash2\` (0,22 GB): el borrador DFlash2, abajo.

## Borrador DFlash2

- Se trae con:

```powershell
$llm = 'D:\LLM'
& "$llm\runtimes\strata\0.2.29\strata.cmd" drafting fetch --mode dflash2 `
  --config "$llm\runtimes\strata\0.2.29\appdata\Local\Strata\install\strata-qwen4-35b-a3b-gsq-rco-iq3_xxs.json"
```

- Descarga [RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2), Apache 2.0, en
  la revisión que fija el Control (`e2d573467f835d61d460885e34eb2b0fdd52f187`; `model.safetensors`, 790.326.352
  bytes, SHA-256 `50dd263ecee4e8e8ec26c1a7c3d3b9630450305483c35cad2f4b60cb7ad3dc9d`), lo comprueba contra sus
  pins, lo empaqueta en `strata-data\dflash2\` (pack `qwen4-35b-a3b-dflash2.q4_0-selq4.pack`, 222.655.488 bytes,
  SHA-256 `5998c27230a728413d0011a3f9522ea9f856b1ccd8d7f078c4a3335b62ff008b`, con su marca `.ok` y el vocabulario
  de borrador) y borra la descarga.
- **En el perfil**: solo `"drafting": "dflash2"`, sin claves `qwen4_mtp`. El servidor arranca el motor con el
  paquete de `strata-data\dflash2\`, encontrado desde la ruta `--pack`, y sin la capa MTP. Línea de arranque:
  `--draft dflash2 --draft-model <pack> --draft-fallback none --spec 6 --draft-conf 0.35 --draft-tap block-input`,
  con el vocabulario de borrador `draft_vocab_latin.bin` (el elegido por el idioma del equipo).
- **Si falta el pack**: el perfil arranca sin borrador, solo con las drafts de búsqueda del motor (`--spec 2`); no
  hay MTP al que recurrir. `strata drafting fetch` lo trae de vuelta.
- **Coste (log)**: el borrador ocupa 327 MiB de VRAM y su cabeza de draft 99,5 MiB (62.102 tokens), frente a 543 y
  170,3 MiB del MTP.
- **Elección**: el usuario comparó ambos borradores en el perfil de texto a 1M (misma petición desde su cliente):
  razonamiento igualado (266 frente a 269 tok/s) y escritura de código un 11 % más rápida con DFlash2 (336 frente
  a 371 tok/s), una petición de cada tipo. Se mantuvo DFlash2 en los ocho perfiles.
- **Volver al MTP** (conservado en disco, sin perfil): cambia `"drafting"` a `"off"` y añade tres claves:

```json
"drafting": "off",
"qwen4_mtp": "D:\\LLM\\models\\qwen4-35b-a3b-gsq-rco\\mtp-rt-blk40",
"qwen4_mtp_mode": "auto",
"qwen4_mtp_spec": 3
```

  El servidor arranca entonces el motor con `--mtp <carpeta> --spec 3 --spec-min-p 0.5`.

## Perfiles

| Lanzador | Alias (`aliases`) | Contexto | Imágenes |
| --- | --- | --- | --- |
| `text-131k.cmd` | `qwen4-35b-a3b-gsq-rco-strata-131k` | 131.072 | no |
| `text-262k.cmd` | `qwen4-35b-a3b-gsq-rco-strata-262k` | 262.144 | no |
| `text-512k.cmd` | `qwen4-35b-a3b-gsq-rco-strata-512k` | 524.288 | no |
| `text-1m.cmd` | `qwen4-35b-a3b-gsq-rco-strata-1m` | 1.048.576 (nativo) | no |
| `vision-131k.cmd` | `qwen4-35b-a3b-gsq-rco-strata-vision-131k` | 131.072 | sí, en la CPU |
| `vision-262k.cmd` | `qwen4-35b-a3b-gsq-rco-strata-vision-262k` | 262.144 | sí, en la CPU |
| `vision-512k.cmd` | `qwen4-35b-a3b-gsq-rco-strata-vision-512k` | 524.288 | sí, en la CPU |
| `vision-1m.cmd` | `qwen4-35b-a3b-gsq-rco-strata-vision-1m` | 1.048.576 (nativo) | sí, en la CPU |

Los ocho usan el runtime 0.2.29 con el borrador DFlash2.

- **`model_name`**: `qwen4-35b-a3b-gsq-rco-iq3_xxs`, la clave de la build de Strata, de la que el servidor deduce
  las reglas de la build y la visión. El nombre propio del perfil va en `aliases`, que `/v1/models` lista y bajo el
  que se responde a las peticiones.
- **Argumentos del motor**: los que escribe el instalador para esta tarjeta, más dos decisiones:
  - `--expert-cache auto --prefill 4096` y `--kv int8`, valores del instalador.
  - `--kv-resident 32768`: lo que Strata da para esta tarjeta y RAM en todos los contextos; el resto de la caché
    de contexto vive en RAM fija (10,3 GiB a 1M).
  - `--ple-io direct`: la tabla n-gram se lee del SSD; sin él, Strata la carga en RAM si cabe (20,3 GiB).
  - `--vram-reserve-mib 1024` en lugar de los 512 de Strata: con 100 MiB libres, Windows pasó memoria de la GPU a
    la RAM y un prompt de 19K tokens se leyó a 749 tok/s en vez de ~4.500. El Control sube una reserva de 512 a
    1280 en esta tarjeta y deja cualquier otro número igual.
- **Visión**: `strata-vision.exe` lee `mmproj-BF16.gguf` en la CPU (8 hilos, hasta 300 tokens por imagen), con el
  modelo `trunk40` y `"gpu": false`.
- **Añadidos por el Control al arrancar**: `--conversation-cache-min-free-mib 8192` y `--conversation-cache-mib
  10240`, su regla para Windows.
- **Razonamiento**: valor por defecto `effort: high`; el `reasoning_effort` de cada petición admite `off`, `low`,
  `high` o `xhigh` (el servidor lee `medium` como `high` y `none` como `off`). Sin presupuesto de thinking: Strata
  aplica el `thinking_budget_tokens` de la petición, y la tarjeta pide hasta 262.144 tokens de razonamiento. Sin
  presupuesto, Strata corta el pensamiento antes de dejar la respuesta un cuarto de `max_tokens`; los límites de
  salida de los clientes son el tope real: 32.768 (131K), 65.536 (262K), 131.072 (512K) y 262.144 (1M) — una
  propuesta (aproximadamente un cuarto del contexto), no valores de la tarjeta.
- **Generador**: [make-qwen4-profiles.py](../profiles/qwen4-35b-a3b-gsq-rco-strata/make-qwen4-profiles.py) escribe
  los ocho lanzadores (`<modalidad>-<contexto>.cmd`) y sus JSON en
  `<raíz>\strata\scripts\models\qwen4-35b-a3b-gsq-rco-strata\`.
  - **No lee el JSON del instalador**: lleva escritos los valores que `strata install` dejó en
    `strata-qwen4-35b-a3b-gsq-rco-iq3_xxs.json` para esta tarjeta, con el contexto, la visión, `log` y `aliases` de
    cada perfil, más `--ple-io direct`, `--vram-reserve-mib 1024`, `"parallel": 1` y `"drafting": "dflash2"`. Si el
    JSON del instalador del equipo destino difiere en otros argumentos, corrige el script antes de usarlo.
  - La raíz y las versiones también están escritas en él: `ROOT = Path(r"D:\LLM")` y la tabla `RUNTIMES`
    (Terminal y motor 0.1.77). Con otra raíz, cambia `ROOT`. La tabla admite una segunda entrada (con sufijo en
    fichero y log) para escribir perfiles de un runtime de respaldo.
  - Solo usa la biblioteca estándar; se ejecuta en Windows con cualquier Python 3, por ejemplo el del Terminal:
    `& "$llm\runtimes\strata\0.2.29\appdata\Local\Strata\terminal\0.1.77\python\python.exe" make-qwen4-profiles.py`.
- **Ficheros de referencia**: [profiles/qwen4-35b-a3b-gsq-rco-strata/](../profiles/qwen4-35b-a3b-gsq-rco-strata/)
  (8 lanzadores + 8 JSON + el generador). Copia los 16 ficheros de perfil a
  `<raíz>\strata\scripts\models\qwen4-35b-a3b-gsq-rco-strata\` con el mismo nombre (raíz y perfiles habilitados:
  `config/setup.json`), o regenera con el script.

## Validación

1. Integridad de los tres artefactos (tamaño y SHA-256 de la tabla de Publicación).
2. `strata install` con salida 0 y sin aviso sobre el archivo del modelo; los tres ficheros descargados no
   cambian. En `appdata\Local\Strata\terminal\` siguen solo `0.1.77` y `current`.
3. `strata drafting fetch` comprueba el borrador contra sus pins; el SHA-256 del pack es el del Control
   (`5998c272...`).
4. Plan sin cargar el modelo, en los ocho perfiles:

```powershell
$llm = 'D:\LLM'
& "$llm\runtimes\strata\0.2.29\strata.cmd" serve --profile "$llm\strata\scripts\models\qwen4-35b-a3b-gsq-rco-strata\text-131k.json" --host 0.0.0.0 --port 8080 --plan
```

   Espera en cada plan: `--draft dflash2` con su pack, `--spec 6 --draft-conf 0.35 --draft-tap block-input`,
   `--ple-io direct`, `--vram-reserve-mib 1024`, el contexto del perfil y ningún `--mtp`; `--vision` solo en los
   de visión.
5. Arranque (solo con permiso del usuario): un lanzador; parada con `Ctrl+C`. Con el servidor arriba:
   `http://localhost:8080/health` y `http://localhost:8080/v1/models` (lista `model_name` y los alias). El log va
   a `D:\LLM\logs\strata\qwen4-35b-a3b-gsq-rco-strata-<perfil>.log`.

## Limitaciones conocidas

- **Aviso falso por encima de 262.144**: el motor escribe al arrancar, una vez, que el contexto se pasó del
  contexto entrenado de 262.144 y que no hay escalado de posiciones. Es falso: el motor compara con un valor por
  defecto en vez del que declara el archivo (Strata issue [#8373](https://github.com/Niko1221/Strata/issues/8373),
  arreglo propuesto en
  [#8612](https://github.com/Niko1221/Strata/pull/8612), aún abierto). El nativo de Qwen4 es 1.048.576: **no
  añadas `--rope-scaling`** como sugiere el aviso; cambiaría las posiciones de un modelo entrenado a 1M sin
  escalado.
- DFlash2 fue evaluado por su autor solo con un contexto de 40.960 tokens; sus cifras publicadas no cubren este
  archivo (`IQ3_XXS`), 1M de contexto ni visión.
- De los ocho perfiles, solo el de texto a 1M se ha ejecutado con DFlash2 (en la comparación anterior); el resto,
  y DFlash2 con imágenes, no se han arrancado. Imágenes y tool calling no comprobados por el agente; la calidad
  frente a los builds en Q4 no se ha medido.
- Memoria registrada con el borrador MTP y el motor 0.1.76 (log de una sesión de una hora, visión a 1M): 6.924 de
  los 10.240 expertos en la tarjeta (7,62 GiB) y los otros 3.316 en 11,3 GiB de RAM; 1.112 MiB de VRAM libres con
  todo cargado. Con DFlash2 y el motor 0.1.77 (texto a 1M): 7.121 expertos en la tarjeta y 1.432 MiB libres.
- El plan de un perfil es el mismo con y sin las claves `qwen4_mtp`.
- Las rutas de los JSON son absolutas; los ficheros de referencia usan `D:\LLM`. Si instalas en otra unidad,
  reescribe el prefijo según [Otra unidad de instalación](../README.md#otra-unidad-de-instalación) y vuelve a
  validar con `serve --plan`.