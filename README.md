# Local Strata setup: Qwen3.8 Flash Next y Qwen4-35B-A3B

Instrucciones detalladas y autocontenidas para replicar en un equipo nuevo el setup de inferencia local de dos
modelos servidos por [Strata](https://github.com/Niko1221/Strata), **ambos sobre Strata 0.2.29**:

| Identificador | Modelo | Pesos | Motor (Strata 0.2.29) | Perfiles | Borrador |
| --- | --- | --- | --- | --- | --- |
| `qwen3.8-flash-next-gsq-rco` | Qwen3.8 Flash Next (MoE 512 expertos/capa en 48 capas, 10 activos/token; nativo 262.144; solo texto) | GSQ-RCO `IQ3_XXS` de ISTA-DASLab | `strata-engine` | texto 131K, 262K | DFlash2 |
| `qwen4-35b-a3b-gsq-rco-strata` | Qwen4-35B-A3B (MoE 10.240 expertos; nativo 1.048.576; texto y visión) | GSQ-RCO `IQ3_XXS` de ISTA-DASLab + tabla n-gram Q8_0 + proyector BF16 de Unsloth | `strata-q4-lite` 0.1.77 | texto y visión 131K, 262K, 512K, 1M | DFlash2 |

Procedimiento por modelo: [Qwen3.8 Flash Next](docs/qwen3.8-flash-next.md) y
[Qwen4-35B-A3B](docs/qwen4-35b-a3b.md). Instrucciones para un agente de IA: [AGENTS.md](AGENTS.md).

Este repositorio no contiene artefactos binarios (pesos GGUF, runtimes, instaladores); todos se obtienen de los
enlaces de la tabla de assets. `.gitignore` excluye los directorios de artefactos (`models/`, `runtimes/`,
`downloads/`, `logs/`) para que nunca se suban al remoto.

## Configuración

[config/setup.json](config/setup.json) es la fuente de verdad del despliegue: raíz de instalación (`root`),
puerto, host, versión de Strata, modelos y perfiles habilitados, y si se conserva el borrador MTP
(`keepMtpDrafter`). Quien replique el setup —humano o agente de IA siguiendo [AGENTS.md](AGENTS.md)— lee ese
fichero primero, confirma sus valores con el usuario y usa su `root` en todos los comandos y en la copia de
perfiles. Las plantillas de [profiles/](profiles/) llevan `D:\LLM` como placeholder; al copiarlas a otra raíz se
reescribe el prefijo a mano (ver [Otra unidad de instalación](#otra-unidad-de-instalación)).

## Hardware del equipo destino

| Componente | Requisito |
| --- | --- |
| Sistema | Windows x64 |
| GPU | NVIDIA GeForce serie 5000 con 16 GB de VRAM (p. ej. RTX 5080), driver con CUDA 13 |
| RAM | 64 GB |
| Almacenamiento | NVMe con ~140 GB libres (pesos ~114 GB, ficheros preparados ~19 GB, runtime ~4 GB) |
| Red | Red privada de confianza (los servidores escuchan en `0.0.0.0:8080` sin autenticación) |

## Assets (enlaces verificados el 2026-12-09)

Tamaños y SHA-256 contrastados con la API de Hugging Face y con los releases de GitHub. Los hashes de los ficheros
de HF son los LFS de la API en la revisión fijada.

### Runtime Strata

| Asset | Enlace |
| --- | --- |
| Release v0.2.29 (instaladores y componentes) | <https://github.com/Niko1221/Strata/releases/tag/v0.2.29> |
| `install.ps1`, `install-manifest.txt`, `SHA256SUMS.txt`, `latest.json` | assets del release v0.2.29 |
| Terminal (Control) 0.1.77 para Windows | `strata-control-0.1.77-windows-x86_64.zip` del release v0.2.29 |
| Motor Qwen4 `strata-q4-lite` 0.1.77 CUDA 13 | `strata-q4-lite-0.1.77-windows-x86_64-cuda-cuda13.tar.gz` del release v0.2.29 |
| Feed de componentes | `strata-feed.json` del release v0.2.29 (fija `strata-engine` 0.1.73 y `strata-q4-lite` 0.1.77 para windows-cuda13, y los paquetes de borrador) |
| Motor Qwen (Flash Next) `strata-engine` 0.1.73 CUDA 13 | `strata-engine-0.1.73-windows-x86_64-cuda-cuda13.tar.gz` del [release v0.2.25](https://github.com/Niko1221/Strata/releases/tag/v0.2.25) (513.439.435 bytes, SHA-256 `565f9ef08481ea807edc19f9ea6f9b30356758089c0eb2bf6265e84c3379b186`), referenciado por el feed de 0.2.29 |

Digestions de los instaladores (de `SHA256SUMS.txt` del release v0.2.29):

| Fichero | SHA-256 |
| --- | --- |
| `install.ps1` | `231b6323ecd99b42ac645056a9c5d162b2e1610ad6d4a8956b24de996c86dde9` |
| `install-manifest.txt` | `d8f57e0e7cd0ec5cd9c6bd2f2154992f053dabf4209e3f86031e1cba4a2c8db0` |
| `latest.json` | `7ed90afe0ddea4013491186d3031dee16d48779112f561a2e935423666ad0182` |
| `strata-feed.json` | `91623d89f1a76334c09b271fbbf08fbd1eaedfaf8f8762563e08db390e991cd3` |
| `strata-control-0.1.77-windows-x86_64.zip` | `3326137c8e8a575a9fba5e82ba214d36337b2c662e208d807297f619120aab12` |
| `strata-q4-lite-0.1.77-windows-x86_64-cuda-cuda13.tar.gz` | `01fadbf3d2e33d00c9a1be936c80a99563525a59e82b1d6fd6141341fc52b808` |

### Pesos en Hugging Face

Descarga directa (enlaces `resolve` en la revisión fijada):

| Fichero local | Repositorio y revisión | Ruta remota | Tamaño (bytes) | SHA-256 |
| --- | --- | --- | ---: | --- |
| Shard 1 Flash Next | [ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF](https://huggingface.co/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF) @ `ed59f92082b1e93c0e96d60a8b11aab089b52f09` | `IQ3_XXS/Qwen3.8-Flash-Next-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf` | 47.039.860.096 | `219ea929900dfa9ef091f3aa473fdba6874b65fcb36526d7d851ac9e95856d15` |
| Shard 2 Flash Next (tabla n-gram) | mismo repositorio y revisión | `IQ3_XXS/Qwen3.8-Flash-Next-GSQ-RCO-IQ3_XXS-00002-of-00002.gguf` | 28.800.138.432 | `316b46f3a2dbd68c900f43136ab9449f9dcc3725dfd8c794847c204bc161e113` |
| Shard 1 Qwen4 | [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF) @ `44ffdcf79f095f919c39039aec829d7591813fe9` | `Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf` | 15.537.914.144 | `6c9edd5ee7913f23bb57160408b0f9c7acf9d92354b84dcaba7bdbc0a0e5b033` |
| Tabla n-gram Qwen4 (Q8_0) | mismo repositorio y revisión | `ngram/Qwen4-35B-A3B-ngram-Q8_0.gguf` | 21.760.487.616 | `537fac733dd303202d4d13e517fd27eb0726b4e6452a45ae6540fa5db067ba0e` |
| Proyector BF16 Qwen4 | [unsloth/Qwen4-35B-A3B-GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) @ `85a51187d937d87d799be9a10fa30732ee31432c` | `mmproj-BF16.gguf` | 902.822.144 | `db3ccef727493272bd338ca87a3e186caaf5fe442118de1c561f7e07ac15a70e` |

La revisión de Qwen4 es la que lleva los pesos MTP de Qwen publicados el 2026-12-07 en `blk.40`. Licencias:
Apache 2.0 en los dos repositorios de ISTA-DASLab (heredada del modelo base) y del repo de Unsloth.

### Borradores DFlash2

| Borrador | Procedencia |
| --- | --- |
| Qwen4 | [RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) @ `e2d573467f835d61d460885e34eb2b0fdd52f187`, Apache 2.0: `model.safetensors`, 790.326.352 bytes, SHA-256 `50dd263ecee4e8e8ec26c1a7c3d3b9630450305483c35cad2f4b60cb7ad3dc9d`. Lo descarga el Control de Strata con `strata drafting fetch`, lo verifica y empaqueta; no se descarga a mano |
| Flash Next | El feed de Strata 0.2.29 sirve el pack `qwen3.8-flash-next-dflash2.strata1.q4_0-selq4.pack` (backend CUDA; 339.694.592 bytes, SHA-256 `4df2e5ab2b47c064afbe662e16e4f06569877125c2d0e2123a4ac755266c664c`), publicado en el [release v0.2.16](https://github.com/Niko1221/Strata/releases/tag/v0.2.16); su base es `incoai/Qwen3.8-Flash-Next-DFlash2` @ `a22a1744e85c17364dcc54a6a420af7135d4c7f6` |

## Layout en el equipo nuevo

La raíz documentada es `D:\LLM` (fíjala en [config/setup.json](config/setup.json)); si instalas en otra unidad,
ver [Otra unidad de instalación](#otra-unidad-de-instalación).

```
D:\LLM\
├── models\
│   ├── qwen3.8-flash-next-gsq-rco\
│   │   ├── IQ3_XXS\                       # los 2 shards GGUF (descarga)
│   │   └── strata-data\
│   │       ├── packs\iq3_xxs\             # paquete preparado por strata install
│   │       └── dflash2\                   # borrador DFlash2
│   └── qwen4-35b-a3b-gsq-rco\
│       ├── Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf
│       ├── Qwen4-35B-A3B-ngram-Q8_0.gguf
│       ├── mmproj-BF16.gguf
│       ├── trunk40-GSQ-RCO-IQ3_XXS.gguf   # escrito por strata install
│       ├── expert-profile-40x256.bin      # escrito por strata install
│       ├── mtp-rt-blk40\                  # borrador MTP: se conserva, ningún perfil lo usa
│       └── strata-data\
│           ├── packs\qwen4-35b-a3b-gsq-rco-iq3_xxs\
│           └── dflash2\
├── runtimes\strata\0.2.29\                # runtime compartido (Terminal, componentes, strata.cmd)
├── downloads\strata-0.2.29\               # instaladores del release
├── strata\scripts\models\<model-id>\      # lanzadores .cmd + JSON por perfil
└── logs\strata\                           # logs de los servidores
```

## Instalación del runtime Strata 0.2.29 (compartido)

1. Descarga los ficheros del instalador del release v0.2.29 (`install.ps1`, `install-manifest.txt`,
   `SHA256SUMS.txt` y `latest.json`) a `$llm\downloads\strata-0.2.29\` y comprueba sus SHA-256 contra
   `SHA256SUMS.txt` (digestions de la tabla anterior). `$llm` es la raíz del despliegue: usa el `root` de
   [config/setup.json](config/setup.json) (ver [Otra unidad de instalación](#otra-unidad-de-instalación)):

```powershell
$llm = 'D:\LLM'   # deployment root: config/setup.json "root"
$dir = "$llm\downloads\strata-0.2.29"
New-Item -ItemType Directory -Path $dir -Force | Out-Null
$base = 'https://github.com/Niko1221/Strata/releases/download/v0.2.29'
foreach ($f in 'install.ps1', 'install-manifest.txt', 'SHA256SUMS.txt', 'latest.json') {
  curl.exe --location --fail --retry 3 --output "$dir\$f" "$base/$f"
}
```

2. Crea el runtime y ejecuta el instalador (pásale rutas absolutas: resuelve las relativas desde su propia
   carpeta; el instalador instala el Terminal 0.1.77 y no toca el `PATH` ni el `%LOCALAPPDATA%` del usuario):

```powershell
$runtime = "$llm\runtimes\strata\0.2.29"
New-Item -ItemType Directory "$runtime\appdata\Local", "$runtime\appdata\Roaming", "$runtime\home" -Force
$env:LOCALAPPDATA = "$runtime\appdata\Local"; $env:APPDATA = "$runtime\appdata\Roaming"
$env:STRATA_DATA_DIR = "$runtime\appdata\Local\Strata"; $env:STRATA_SETTINGS_FILE = "$runtime\appdata\Roaming\Strata\settings.json"
$env:STRATA_HOME = "$runtime\home"; $env:STRATA_NO_PATH = '1'
$env:STRATA_FEED = 'https://github.com/Niko1221/Strata/releases/download/v0.2.29'
& "$dir\install.ps1"
# El instalador escribe configuraciones de ejecución en appdata\Local\Strata\install, que no crea.
New-Item -ItemType Directory "$runtime\appdata\Local\Strata\install" -Force
```

3. Crea `$llm\runtimes\strata\0.2.29\strata.cmd`, el wrapper que mantiene todo el estado de Strata dentro de
   la carpeta del runtime:

```bat
@echo off
rem Runs the Strata Terminal with all of its state (components, run configs, settings, logs) kept inside this folder.
setlocal
set "STRATA_ROOT=%~dp0"
set "STRATA_ROOT=%STRATA_ROOT:~0,-1%"
set "LOCALAPPDATA=%STRATA_ROOT%\appdata\Local"
set "APPDATA=%STRATA_ROOT%\appdata\Roaming"
set "STRATA_DATA_DIR=%STRATA_ROOT%\appdata\Local\Strata"
set "STRATA_SETTINGS_FILE=%STRATA_ROOT%\appdata\Roaming\Strata\settings.json"
set "STRATA_HOME=%STRATA_ROOT%\home"
call "%STRATA_ROOT%\appdata\Local\Strata\terminal\0.1.77\bin\strata.cmd" %*
exit /b %ERRORLEVEL%
```

4. **No ejecutes `strata update` a ciegas**: el feed de 0.2.29 ofrece ya el Control 0.1.78, y sus componentes son
   `strata-engine` 0.1.73 (Flash Next) y `strata-q4-lite` 0.1.77 (Qwen4) para windows-cuda13. Instala los
   componentes con la preparación de cada modelo (abajo) y registra las versiones que queden.

## Otra unidad de instalación

La raíz se fija en `root` de [config/setup.json](config/setup.json) (por defecto `D:\LLM`). Los lanzadores `.cmd`
no dependen de la unidad: calculan la raíz (`LLM_ROOT`) desde su propia ruta. Lo que lleva rutas absolutas son los
JSON de cada perfil (Strata no documenta rutas relativas en su configuración) y los comandos de la documentación,
que usan la variable `$llm` con el valor del config. Los JSON de referencia de [profiles/](profiles/) usan
`D:\LLM`; si instalas en otra raíz, reescribe el prefijo a mano después de copiar los perfiles a la máquina y
vuelve a validar cada plan con `serve --plan`:

```powershell
$root = 'E:\LLM'                       # raíz real del despliegue en esta máquina
$escaped = $root.Replace('\', '\\')    # el JSON escapa las barras invertidas
Get-ChildItem "$root\strata\scripts\models" -Recurse -Filter *.json | ForEach-Object {
  (Get-Content $_.FullName -Raw).Replace('D:\\LLM', $escaped) | Set-Content $_.FullName -NoNewline
}
```

## Setup por modelo

Orden completo, con comandos y comprobaciones, en el documento de cada modelo:

- **Qwen3.8 Flash Next**: [docs/qwen3.8-flash-next.md](docs/qwen3.8-flash-next.md). Descarga los 2 shards,
  `strata install --family qwen --model IQ3_XXS ... --drafter dflash2`, borrador DFlash2 desde el feed, 2 perfiles
  de texto (131K y 262K).
- **Qwen4-35B-A3B**: [docs/qwen4-35b-a3b.md](docs/qwen4-35b-a3b.md). Descarga los 3 ficheros, `strata install
  --family qwen4-35b-a3b --model GSQ-RCO-IQ3_XXS ... --prepared-beside-files`, borrador DFlash2 con
  `strata drafting fetch`, 8 perfiles texto/visión (131K/262K/512K/1M).

## Ficheros de perfil

[profiles/](profiles/) contiene los lanzadores `.cmd` y los JSON del motor de ambos modelos, con nombres
`<modalidad>-<contexto>`: el lanzador y su JSON comparten base (`text-131k.cmd` + `text-131k.json`,
`vision-1m.cmd` + `vision-1m.json`):

- `profiles/qwen3.8-flash-next-gsq-rco/`: 2 lanzadores + 2 JSON (texto 131K y 262K), adaptados al runtime 0.2.29
  (Terminal 0.1.77). La ruta `--expert-profile` de referencia apunta a `terminal\0.1.77\data\expert-profile.bin`:
  contrástala con el JSON que escriba el instalador en el equipo destino.
- `profiles/qwen4-35b-a3b-gsq-rco-strata/`: 8 lanzadores + 8 JSON (texto y visión en 131K/262K/512K/1M) + el
  generador `make-qwen4-profiles.py` (regenera los perfiles desde el JSON del instalador, con los mismos nombres).

Copia cada par a `<raíz>\strata\scripts\models\<model-id>\` con el mismo nombre — solo los habilitados en
[config/setup.json](config/setup.json). Los comentarios de los ficheros se han limpiado para no referirse a otros
despliegues; los parámetros no cambian.

## Uso

```powershell
D:\LLM\strata\scripts\models\qwen3.8-flash-next-gsq-rco\text-131k.cmd
D:\LLM\strata\scripts\models\qwen4-35b-a3b-gsq-rco-strata\text-131k.cmd
D:\LLM\strata\scripts\models\qwen4-35b-a3b-gsq-rco-strata\vision-1m.cmd
```

Sustituye `D:\LLM` por tu raíz de despliegue si instalaste en otra unidad (ver
[Otra unidad de instalación](#otra-unidad-de-instalación)).

- El terminal queda vinculado al servidor y muestra carga, procesamiento de prompt y velocidad en tiempo real;
  parada con `Ctrl+C` en ese terminal.
- API OpenAI y Anthropic en `http://localhost:8080/v1`; salud en `/health` (solo responde con el servidor
  arriba, así que también indica si el puerto está libre); modelos en `/v1/models`.
- Solo un perfil puede usar el puerto 8080 a la vez: comprueba `/health` y el listener antes de arrancar otro.
- El log de cada servidor va a `D:\LLM\logs\strata\`.

## Seguridad y licencias

- Los perfiles escuchan en `0.0.0.0:8080` **sin autenticación**: usa solo una red privada de confianza; no abras
  el firewall ni expongas el equipo a Internet; no cambies reglas del firewall.
- Modelos y borradores: Apache 2.0 (ISTA-DASLab, Unsloth, RadixArk e incoai, según sus tarjetas).

## Verificación de los enlaces

Los enlaces de la tabla de assets se verificaron el 2026-12-09 con la API de Hugging Face (revisión, tamaño y
SHA-256 LFS) y con la API de GitHub (releases y digestions). Antes de descargar en un equipo nuevo, repite la
comprobación: los releases y revisiones pueden cambiar. El procedimiento para un agente está en
[AGENTS.md](AGENTS.md).