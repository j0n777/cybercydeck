# Atalhos: o "stream deck" da CyberCYDeck

A tela **Atalhos** mostra até 18 botões (9 por página). Cada toque pede para um programa no seu computador,
o `host/atalhos.py`, executar uma ação: abrir um app, tocar/pausar o Spotify, começar a gravar no OBS, apertar um
atalho de teclado, chamar um webhook… Os botões ficam num arquivo JSON que você **ou o seu agente de IA** edita;
o programa relê o arquivo sozinho, e a placa pega a lista nova ao abrir a tela (ou ao tocar no rodapé).

```
 CYD (tela Atalhos)  ── toque ──>  atalhos.py no computador  ──>  app / OBS / teclado / webhook
        <── lista de botões (GET /botoes) ──
```

## 1. No computador
Precisa só de Python 3.8+ (Mac, Windows ou Linux).
```bash
python3 host/atalhos.py
```
Na primeira vez ele cria `host/atalhos.json` com botões de exemplo e mostra:
```
[atalhos] endereço para a placa: http://192.168.0.20:8787
[atalhos] token (copie para o portal da placa): ...
```
O token fica em `~/.config/cybercydeck/atalhos-token` (só o seu usuário lê). Para ver de novo: `--mostrar-token`.

**Windows:** instale o Python pelo [python.org](https://www.python.org/downloads/) (marque "Add python.exe to PATH") e rode
`py host\atalhos.py`. Na primeira vez o Firewall do Windows pergunta: libere só em **redes privadas**. Para `teclas`
e `midia`: `py -m pip install pynput`. O arquivo de exemplo já vem com caminhos do Windows (Spotify por `spotify:`,
OBS em `%ProgramFiles%\obs-studio\bin\64bit\obs64.exe`, recorte de tela com `win+shift+s`).

**Mac:** na primeira vez que um botão usar `teclas` ou `midia`, o macOS pede permissão de Acessibilidade/Automação
para o Terminal: aceite em Ajustes › Privacidade e Segurança.
**Linux:** `teclas` e `midia` usam o pacote `pynput` (`pip install pynput`).

## 2. Na placa
Ligue o módulo **Atalhos** em Config › Módulos. Em Config › Pelo celular, seção **Atalhos**, cole o endereço e o token.

## 3. Os botões (`atalhos.json`)
```json
{
  "obs": { "host": "127.0.0.1", "porta": 4455, "senha": "" },
  "botoes": [
    { "id": "spotify", "nome": "Spotify", "cor": "verde", "acao": { "tipo": "abrir", "app": "Spotify" } },
    { "id": "gravar",  "nome": "Gravar",  "cor": "vermelho", "acao": { "tipo": "obs", "acao": "gravar" } }
  ]
}
```
| Campo | Regra |
|---|---|
| `id` | único, sem espaços (ex.: `obs-gravar`) |
| `nome` | o que aparece no botão; até ~12 letras cabem grandes, até 16 em duas linhas |
| `cor` | `verde`, `laranja`, `azul`, `vermelho`, `amarelo`, `roxo`, `rosa` ou `cinza` |
| `acao` | um dos tipos abaixo |

| `tipo` | Campos | O que faz |
|---|---|---|
| `abrir` | `app` | abre um aplicativo. Mac: o nome (`"Spotify"`). Windows: o caminho do `.exe` (aceita `%ProgramFiles%`; o programa abre a partir da pasta dele, como o OBS exige) ou um link registrado (`"spotify:"`). Linux: o comando |
| `url` | `url` | abre o link no navegador padrão |
| `comando` | `cmd` | roda um comando no terminal, como o seu usuário (ex.: `"say pronto"`, um script seu) |
| `teclas` | `teclas` | aperta um atalho: `"cmd+shift+4"`, `"ctrl+alt+t"`, `"f5"` |
| `midia` | `acao`: `tocar`, `proxima`, `anterior` | controla a música (no Mac, o app em `app`, padrão Spotify) |
| `obs` | `acao`: `gravar`, `transmitir`, `cena` (+`cena`), `mudo` (+`fonte`), `pedido` (+`pedido`, `dados`) | controla o OBS pelo WebSocket |
| `webhook` | `url`, opcional `dados`, `cabecalhos` | faz um POST (n8n, Home Assistant, Zapier…) |

### OBS
O OBS 28 ou mais novo já vem com o WebSocket. Ligue em **Ferramentas › Configurações do servidor WebSocket**
(porta 4455). Se ativar senha, coloque em `"obs": {"senha": "..."}` ou na variável de ambiente `OBS_SENHA`.
`pedido` aceita qualquer pedido do [protocolo do obs-websocket](https://github.com/obsproject/obs-websocket/blob/master/docs/generated/protocol.md)
(ex.: `{"tipo": "obs", "acao": "pedido", "pedido": "SaveReplayBuffer"}`).

Teste um botão sem a placa: `python3 host/atalhos.py --testar gravar`.

## Para o seu agente de IA criar botões
Cole isto no seu agente (Claude Code, Hermes, etc.):

> Edite o arquivo `host/atalhos.json` da CyberCYDeck. Ele tem `botoes`: uma lista de objetos com `id` (único, sem
> espaços), `nome` (até 16 letras), `cor` (verde, laranja, azul, vermelho, amarelo, roxo, rosa, cinza) e `acao`.
> Tipos de `acao`: `abrir` {app}, `url` {url}, `comando` {cmd}, `teclas` {teclas como "cmd+shift+4"},
> `midia` {acao: tocar|proxima|anterior}, `obs` {acao: gravar|transmitir|cena+cena|mudo+fonte|pedido+pedido},
> `webhook` {url, dados}. Mantenha o JSON válido; no máximo 18 botões. Para algo complexo, escreva um script e
> use `comando` para rodá-lo. Teste com `python3 host/atalhos.py --testar <id>`.

O programa recusa `id` repetido e botão sem `acao`; um JSON quebrado mantém a última versão boa e o erro aparece
no rodapé da tela.

## Rodar sozinho ao ligar o computador
- **Mac:** Ajustes › Geral › Itens de Início, ou um `launchd` com `python3 /caminho/host/atalhos.py`.
- **Linux:** um serviço do systemd de usuário (`systemctl --user`), como o `deckd.service` de exemplo.
- **Windows:** um atalho para `pythonw atalhos.py` na pasta `shell:startup`.

## Segurança
- Só quem tem o token aciona os botões, e só a rede local deve alcançar a porta 8787: não abra no roteador.
- A placa só pode apertar os botões que existem no arquivo; ela não manda comandos.
- `comando` roda com o seu usuário: coloque ali só o que você rodaria no terminal.
