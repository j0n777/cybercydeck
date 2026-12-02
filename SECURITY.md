# Segurança

Achou uma falha (por exemplo, um jeito de mudar a configuração da placa sem a senha do painel, de ler um token
pelo portal ou de executar algo pelo `atalhos.py` sem o token)?

**Não abra uma issue pública.** Use **[Report a vulnerability](https://github.com/j0n777/cybercydeck/security/advisories/new)**
(aba Security do repositório). Diga a versão do firmware, o passo a passo e o impacto. A resposta vem por lá.

## O que o projeto faz para proteger você
- Senhas e tokens ficam só na placa (NVS) ou no seu computador; nunca no repositório nem em URLs.
- O portal pede a senha do painel, que só aparece na tela da placa, para salvar e para atualizar.
- Atualizações pelo GitHub são conferidas com SHA-256 antes de gravar.
- O `atalhos.py` só executa botões que existem no seu arquivo, e só com o token.
- Home Assistant, Pi-hole e atalhos foram feitos para a rede local: não exponha essas portas na internet.

Versões com suporte: a mais recente.
