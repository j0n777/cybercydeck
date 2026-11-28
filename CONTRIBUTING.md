# Contribuindo

Obrigado pelo interesse! Algumas regras simples:

1. **Abra uma issue antes** de mudanças grandes, para alinharmos a ideia.
2. **Espaço é curto:** o firmware ocupa ~96% da partição de app (duas cópias, para a atualização pelo Wi-Fi).
   Diga no PR quanto o build cresceu (`pio run` mostra o "Flash:").
3. **Testes:** se mexer em `src/ical.cpp`, `src/rss.cpp` ou `src/vt.cpp`, rode os testes de `tests/`
   (veja a seção Desenvolvimento do README). O GitHub Actions roda os mesmos em todo PR.
4. **Nada de segredos:** senhas, tokens, IPs e nomes de máquina nunca vão no código. Tudo é configurado na placa.
5. Textos da tela em português do Brasil; código, comentários e commits em inglês.
6. Interface: tema claro, poucas palavras, alvos de toque de pelo menos ~40 px.

Ao abrir o PR, descreva o que mudou, por que, como testou (de preferência numa CYD real) e os riscos.
