<div align="center">

# CyberCYDeck

**Painel de mesa e tela de cyberdeck para a ESP32 "Cheap Yellow Display" (CYD).**<br>
Bitcoin, clima, agenda, Pi-hole, manchetes, terminal SSH, rádio e o seu agente de IA numa tela de 2,8" que custa pouco.

[![Estrelas](https://img.shields.io/github/stars/j0n777/cybercydeck?style=flat&logo=github&label=estrelas&color=f5a623)](https://github.com/j0n777/cybercydeck/stargazers)
[![Versão](https://img.shields.io/github/v/release/j0n777/cybercydeck?label=vers%C3%A3o&color=ff7a1a)](https://github.com/j0n777/cybercydeck/releases/latest)
[![Build](https://img.shields.io/github/actions/workflow/status/j0n777/cybercydeck/build.yml?branch=main&label=build)](https://github.com/j0n777/cybercydeck/actions/workflows/build.yml)
[![Downloads](https://img.shields.io/github/downloads/j0n777/cybercydeck/total?label=downloads&color=4c9be8)](https://github.com/j0n777/cybercydeck/releases)
[![Licença MIT](https://img.shields.io/github/license/j0n777/cybercydeck?label=licen%C3%A7a&color=2ea44f)](LICENSE)
<br>
[![ESP32](https://img.shields.io/badge/ESP32-2432S028R-e7352c?logo=espressif&logoColor=white)](docs/hardware.md)
[![PlatformIO](https://img.shields.io/badge/PlatformIO-Arduino-f5822a?logo=platformio&logoColor=white)](platformio.ini)
[![Último commit](https://img.shields.io/github/last-commit/j0n777/cybercydeck?label=%C3%BAltimo%20commit)](https://github.com/j0n777/cybercydeck/commits/main)
[![PRs bem-vindos](https://img.shields.io/badge/PRs-bem--vindos-8a63d2)](CONTRIBUTING.md)

### [⚡ Gravar na placa pelo navegador](https://j0n777.github.io/cybercydeck/)
<sub>Chrome ou Edge no computador, placa no USB, um clique. Sem instalar nada.</sub>

<!-- TELAS -->

</div>

---

## Sumário
[O que faz](#o-que-faz) · [Começo rápido](#começo-rápido) · [Hardware](#hardware) · [Telas e módulos](#telas-e-módulos) ·
[Atualizações](#atualizações) · [Privacidade](#privacidade) · [Desenvolvimento](#desenvolvimento) · [Roteiro](#roteiro) ·
[Créditos](#créditos)

## O que faz
A mesma placa funciona de dois jeitos:

| | Painel de mesa (Wi-Fi) | Tela de cyberdeck (USB) |
|---|---|---|
| **Para quê** | informação do dia a dia sem pegar o celular | status do deck portátil, mesmo sem internet |
| **Mostra** | relógio, Bitcoin, clima, agenda, manchetes, seguidores, Pi-hole, Home Assistant, máquinas, agente de IA, rádio, atalhos para o computador | bateria, CPU/RAM/temperatura, Wi-Fi, 4G, GPS, mensagens Meshtastic |
| **Fonte** | APIs públicas (HTTPS), seus links iCal e RSS, serviços da rede local (Pi-hole, Home Assistant, n8n) e o Hermes (WebSocket) | `deckd` no Orange Pi / Raspberry Pi pela serial USB |


> **Estado:** painel, agenda iCal e Pi-hole testados numa CYD real; manchetes RSS e terminal SSH em teste na 0.4.0.
> O lado do deck (`deckd` no Orange Pi Zero 2W) ainda não foi testado em hardware real.

## Começo rápido
1. **Grave:** abra **[j0n777.github.io/cybercydeck](https://j0n777.github.io/cybercydeck/)**, ligue a CYD no USB e clique em instalar.
2. **Conecte:** a placa cria a rede Wi-Fi `CyberCYDeck` e mostra na tela a senha e um QR code. Entre nela pelo
   celular e escolha o seu Wi-Fi (ou use **Config › Wi-Fi** na própria tela).
3. **Personalize:** em **Config › Pelo celular**, leia o QR code e preencha só o que quiser: cidade, agenda (iCal),
   links RSS, Pi-hole, Home Assistant, feed. Tudo fica na placa.
4. Escolha até 4 itens da tela inicial em **Config › Início** e os módulos em **Config › Módulos**.
5. Tema em **Config** (toque no nome): Claro, Terminal, Terminal claro ou **Painel** (escuro, com anéis de progresso).

## Hardware
| Peça | Observação |
|---|---|
| **ESP32-2432S028R** ("Cheap Yellow Display") | 2,8", 320×240, toque resistivo, LED RGB, slot SD |
| Cabo USB de dados | o de só carga não grava |
| *Opcional:* Orange Pi Zero 2W ou Raspberry Pi | para o modo cyberdeck; lista completa em [`docs/hardware.md`](docs/hardware.md) |

## Telas e módulos
| Módulo | O que mostra | Precisa de |
|---|---|---|
| **Bitcoin** | preço em US$ e R$, variação, taxas on-chain em R$ (e sat/vB), medo e ganância | nada |
| **Clima** | agora, sensação, vento, chuva, UV, sol, próximas 6 h e 3 dias | nada (cidade ou IP) |
| **Agenda** | próximos compromissos, com eventos repetidos | link iCal |
| **Manchetes** | até 5 títulos de até 3 fontes | links RSS/Atom ou feed |
| **Pi-hole** | % bloqueado, clientes, lista e top 5 domínios bloqueados | Pi-hole v6 na rede |
| **Casa** | entidades do Home Assistant | Home Assistant na rede |
| **Máquinas** | servidores no ar e uso de IA | workflow n8n |
| **Agente** | estado, cartões e aprovações do Hermes | Hermes Gadget |
| **Rádio** | propagação HF e próxima passagem da ISS | nada |
| **Terminal** | SSH de verdade com teclado na tela | um servidor SSH |
| **Atalhos** | seu "stream deck": abre apps, Spotify, grava no OBS, atalhos de teclado, webhooks | `host/atalhos.py` no computador |
| **Jogos** | Tanques (artilharia por turno) | nada |
| **Modo apagão** | últimos dados conhecidos quando a internet cai | nada |
| **Deck / Mesh** | bateria, sistema, 4G, GPS, Meshtastic | `deckd` no host |

<details>
<summary><b>Agenda (Google, Outlook, Proton...)</b></summary>

No Google Agenda, abra **Configurações** › o seu calendário › **Integrar agenda** e copie o
**Endereço secreto no formato iCal**. Cole no portal da placa, em **Agenda**. A placa lê o arquivo a cada 15 min,
enquanto baixa, e guarda só os próximos compromissos (eventos repetidos, cancelados e remarcados incluídos).
Serve qualquer link `.ics` (Outlook, Nextcloud, Proton...). Esse endereço dá acesso à agenda: não compartilhe; se vazar,
use **Redefinir** no Google. Sem link, a agenda vem do feed.
</details>

<details>
<summary><b>Manchetes (RSS)</b></summary>

No portal, em **Notícias**, cole até 3 links RSS ou Atom, um por linha (ex.: `https://g1.globo.com/rss/g1/tecnologia/`).
A placa lê cada link a cada 15 min, para de baixar assim que tem os títulos e alterna as fontes na tela.
Com links RSS, as manchetes do feed são ignoradas; sem eles, valem as do feed.

Exemplos testados: `https://www.livecoins.com.br/feed/`, `https://portaldobitcoin.uol.com.br/feed/`,
`https://g1.globo.com/rss/g1/tecnologia/`, `https://news.ycombinator.com/rss`, `https://www.infomoney.com.br/feed/`.
</details>

<details>
<summary><b>Pi-hole e clima</b></summary>

Endereço e senha (ou senha de app) do Pi-hole v6 no portal. A tela mostra o % bloqueado, clientes, tamanho da lista e
os 5 domínios mais bloqueados do dia (`/api/stats/top_domains?blocked=true`). Só na rede local.

[Open-Meteo](https://open-meteo.com/), sem chave: agora (temperatura, sensação, umidade, vento com direção, chuva, UV,
nascer e pôr do sol), as próximas 6 horas com chance de chuva e os próximos 3 dias.
</details>

<details>
<summary><b>Agente (Hermes): aprovações e avisos</b></summary>

Com o [Hermes Gadget](https://github.com/Adolanium/hermes-gadget-sdk) pareado, as perguntas do Hermes (comando perigoso,
`/new`, troca de modelo) chegam como **aprovação pendente**: a barra de cima da tela inicial avisa, o LED fica azul
e a pergunta espera na tela **Agente**. **Aprovar** pede um segundo toque em até 4 s; **Recusar** responde na hora.
Se a pergunta expirar, o Hermes trata como sem resposta. Quedas de internet, máquinas que caem ou voltam, bateria
baixa do deck e cartões do agente vão para **Avisos** (toque na barra de cima).

Pareamento passo a passo: [`docs/hermes.md`](docs/hermes.md).
</details>

<details>
<summary><b>Máquinas e uso de IA (n8n)</b></summary>

Veja [`n8n/README.md`](n8n/README.md): um workflow pronto para importar, mais o `host/sinal.py` que cada máquina roda.
</details>

<details>
<summary><b>Terminal SSH</b></summary>

Em **Mais › Terminal** abre um prompt `cyd$`. Digite `ssh usuario@192.168.0.20` (ou `ssh -p 2222 usuario@host`) e a senha
quando pedir: é um terminal de verdade (53×18, cores, nano, top, less, vim), com teclado na tela (esc, tab, ctrl, setas).
- A senha é pedida na hora e não fica guardada. Login por chave ficou de fora: precisaria de ~125 KB a mais e não cabe
  junto com as duas cópias do firmware que mantêm a atualização pelo Wi-Fi.
- Na primeira conexão com um servidor a placa mostra a identidade dele (SHA256) e pergunta se confia, como o `ssh` do
  computador. Se a identidade mudar depois, recusa (pode ser um ataque) até você rodar `esquecer host`.
- Outros comandos: `hosts`, `limpar`, `ajuda`; seta pra cima repete os últimos.
- Enquanto uma sessão está aberta, a placa pausa as buscas de dados pela internet para sobrar memória.
</details>

<details>
<summary><b>Modo apagão</b></summary>

A placa testa a saída para a internet a cada minuto (conexão TCP a 1.1.1.1 e 9.9.9.9, sem enviar dados).
Depois de 3 min sem internet, uma tela passiva troca sozinha para **Modo apagão**: há quanto tempo caiu,
os últimos valores conhecidos com a idade de cada um, Wi-Fi e Pi-hole da rede local, ou bateria, mesh,
GPS e 4G quando o deck está ligado. Quando a internet volta, ela retorna para o início. Dá para desligar no portal.
</details>

<details>
<summary><b>Rádio (HF e ISS)</b></summary>

Índices solares (SFI, K, A, manchas) e condição das bandas de HF de dia e de noite, do
[N0NBH](https://www.hamqsl.com/solar.html), e a próxima passagem da ISS acima de 10°, calculada na própria placa
(SGP4) com a órbita da [CelesTrak](https://celestrak.org/) e a localização da cidade do clima (ou do IP).
Os dados só são buscados quando a tela é aberta, no máximo a cada 30 min; a órbita, a cada 12 h.
</details>

<details>
<summary><b>Jogos</b></summary>

**Tanques**: artilharia por turno contra a placa. Toque no céu para mirar (direção e força) ou ajuste
ângulo e força nos botões; o vento muda a cada rodada e a mira da placa melhora com o tempo.
</details>

<details>
<summary><b>Modo cyberdeck: instalar o deckd no Linux</b></summary>

```
cd host && sudo ./install.sh
sudo nano /etc/deckd.ini      # porta do Meshtastic, tipo de bateria...
journalctl -u deckd -f
```
Teste sem a placa: `python3 host/deckd.py --stdout --once`.

Formato da linha enviada: [`docs/deck-protocol.md`](docs/deck-protocol.md).
</details>

<details>
<summary><b>Atalhos (stream deck)</b></summary>

Rode `python3 host/atalhos.py` no computador (Mac, Windows ou Linux, sem instalar nada), cole o endereço e o token no
portal, e edite os botões em `host/atalhos.json` — à mão ou pedindo para o seu agente de IA. Tudo em
[`docs/atalhos.md`](docs/atalhos.md).
</details>

<details>
<summary><b>Alto-falante</b></summary>

A CYD tem um amplificador (SC8002B) no GPIO26 e um conector de 2 pinos (JST 1,25 mm, marcado SPEAK) para um
alto-falante pequeno de 8 Ω. Com ele ligado, a placa apita nos avisos (portal: "Bipe nos avisos") e quando o agente
chama a ação `beep`.
</details>

<details>
<summary><b>Controle IR</b></summary>

Ainda não implementado: veja [`docs/controle-ir.md`](docs/controle-ir.md).
</details>

## Atualizações
**Primeira vez, pelo navegador:** abra **https://j0n777.github.io/cybercydeck/** no Chrome ou no Edge de um computador,
ligue a placa no USB e clique em instalar. A página sempre traz a versão mais nova.

**Depois, pela própria placa:** ela consulta as releases do GitHub ao ligar e a cada 12 h. Quando há versão nova,
aparece um aviso e, em **Config**, a linha da versão diz "nova versão: toque para instalar" (dois toques). Também dá
no portal, em **Firmware**. A placa baixa o `-ota.bin` da release por HTTPS, confere o SHA-256 contra o
`SHA256SUMS.txt` da mesma release enquanto grava, e só então troca de versão. Wi-Fi e configurações ficam.

**Outras formas:** `http://<ip-da-placa>/update` com o `.bin` e o PIN; ou `pio run -t upload`. A imagem `-full.bin`
das releases vai em 0x0 e apaga as configurações salvas.

#### Publicar uma versão
Mude `FW_VERSION` em `src/app.h` e faça o merge na `main`. O GitHub Actions testa, compila, cria a release
`v<versão>` com os `.bin` e atualiza a página de gravação. Pull requests só testam e compilam. Em fork, troque
`UPDATE_REPO` em `src/app.h`.

## Privacidade
Nenhuma senha, token ou endereço vem no código: tudo é digitado na própria placa e fica na memória dela.
Campos de senha nunca são mostrados de volta. O feed usa `Authorization: Bearer` com o token que você escolher.
- O portal pede a senha do painel (8 dígitos, mostrada só na tela da placa) para salvar e para atualizar; na atualização ela vai num cabeçalho, nunca na URL.
- `/status` e `/log` não mostram senhas, tokens nem endereços com parâmetros.
- Home Assistant, Pi-hole e controle da casa só pela rede local.

## Desenvolvimento
```bash
pio run                 # compila
pio run -t upload       # grava pela USB
pio device monitor      # serial a 115200
# testes que rodam no computador
g++ -Wall -o /tmp/ical tests/ical/teste.cpp src/ical.cpp && /tmp/ical tests/ical/exemplo.ics
g++ -Wall -o /tmp/rss tests/rss/teste.cpp src/rss.cpp && /tmp/rss
g++ -Wall -o /tmp/vt tests/vt/teste.cpp src/vt.cpp && /tmp/vt
```
Capturas de tela pela rede, com dados de exemplo: `python3 tools/capturas.py <ip-da-placa>` (salva em `docs/telas/`).

<details>
<summary><b>Estrutura do repositório</b></summary>

| Pasta | O quê |
|---|---|
| `src/` | firmware PlatformIO da CYD |
| `host/` | `atalhos.py` (stream deck), `sinal.py` (máquinas), `deckd.py` (serviço do deck), `deckd.ini.example`, `deckd.service`, `install.sh` |
| `docs/deck-protocol.md` | formato da linha `deck {json}` |
| `docs/feed.md` | JSON do feed (agenda, manchetes, máquinas, uso de IA) e dos seguidores |
| `docs/hardware.md` | lista de peças do cyberdeck e observações |
| `docs/hermes.md` | como parear a tela Agente com o Hermes |
| `docs/controle-ir.md` | Controle IR: o que falta e o hardware |
| `docs/atalhos.md` | Atalhos (stream deck): botões, tipos de ação, OBS, para o seu agente |
| `n8n/` | workflow do feed (máquinas, uso de IA) para importar no n8n |
| `site/` | página de gravação pelo navegador (publicada no GitHub Pages) |
| `tests/` | testes dos leitores de iCal e RSS e do terminal; rodam no computador e no GitHub Actions |
</details>

<details>
<summary><b>Diagnóstico e comandos pela USB</b></summary>

`http://<ip-da-placa>/status` (memória, o que carregou, erros) e `http://<ip-da-placa>/log` (últimas linhas do log).
Não mostram senhas, tokens nem endereços com parâmetros.

`status`, `cfg`, `set <chave> <valor>` (nome, feed, token, ical, rss (links separados por `|`), n8n, phurl, phpass, city, mods, night, beep, theme, anim, apagao),
`nav <tela>`, `shot`, `tap x y`, `led <cor>`, `beep`, `restart`, `factory`, `deck {json}` (usado pelo deckd),
e para testes `hermes {json}` (injeta uma mensagem do Hermes, ex.: um `prompt`) e `notify <texto>`.
</details>

## Roteiro
- [x] Tela Deck e Mesh alimentadas pelo host; hora vinda do deck
- [ ] Testar no Orange Pi Zero 2W com bateria, Meshtastic e modem 4G reais
- [ ] Responder mensagens Meshtastic pela tela (respostas rápidas)
- [ ] SMS e chamadas pelo modem (ModemManager)
- [ ] Case impresso em 3D
- [ ] Contador de vendas com alerta (webhook da plataforma → n8n → feed)
- [ ] Aprovações vindas do n8n, além do Hermes
- [ ] Login SSH por chave (precisa de mais espaço de firmware)
- [ ] Teclado do Cardputer para o terminal

Ideias e bugs: [abra uma issue](https://github.com/j0n777/cybercydeck/issues/new/choose). Contribuições: [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Créditos
- Certificados: raízes da Mozilla (pacote certifi) mais três raízes antigas ainda usadas em assinaturas cruzadas,
  num pacote compacto (`tools/gen_ca_bundle.py`): cada conexão HTTPS só lê a raiz que assinou o site.
- Fontes Barlow, Chakra Petch e IBM Plex Mono (SIL Open Font License 1.1), convertidas para VLW por `tools_fontgen.py`
  só com os caracteres usados.
- Propagação: dados de Paul Herrman, N0NBH ([hamqsl.com](https://www.hamqsl.com/solar.html)). Órbita da ISS: [CelesTrak](https://celestrak.org/).
  Cálculo de passagens: [Sgp4-Library](https://github.com/Hopperpop/Sgp4-Library) (MIT).
- Terminal: [LibSSH-ESP32](https://github.com/ewpa/LibSSH-ESP32), port do [libssh](https://www.libssh.org/) (LGPL-2.1).
- [LovyanGFX](https://github.com/lovyan03/LovyanGFX), [ArduinoJson](https://arduinojson.org/),
  protocolo do [Hermes Gadget SDK](https://github.com/Adolanium/hermes-gadget-sdk), [Meshtastic](https://meshtastic.org/).

## Licença
[MIT](LICENSE). As fontes seguem a SIL Open Font License 1.1 e as bibliotecas, as licenças delas.

<div align="center">

---

Gostou? Deixe uma ⭐ — ajuda o projeto a chegar em mais gente.

[![Histórico de estrelas](https://api.star-history.com/svg?repos=j0n777/cybercydeck&type=Date)](https://star-history.com/#j0n777/cybercydeck&Date)

</div>
