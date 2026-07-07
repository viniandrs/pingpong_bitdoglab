# PONG BATTLE - BitDogLab V7
Jogo de Ping-Pong entre duas BitDogLab conectadas via UART

## 🎮 Sobre o Projeto
Este projeto implementa um jogo de Ping-Pong multiplayer entre duas placas BitDogLab V7, utilizando comunicação UART para sincronização entre os dispositivos. O jogo segue uma arquitetura cliente-servidor (host-client) onde uma placa utiliza o código do arquivo `host.py` e a outra o código do arquivo `client.py`.

## ✨ Características
- **Multiplayer Local**: Duas BitDogLab conectadas via cabo UART

- **Arquitetura Cliente-Servidor**: Host controla a lógica do jogo, Client replica o estado

- **Controle por Joystick**: Cada jogador controla sua raquete usando o joystick analógico KY023

- **Display OLED**: Visualização do jogo em cada placa com perspectiva invertida para o client

- **Sistema de Estados**: Menu, Jogo em Andamento e Game Over

- **Sistema de Prontidão**: Ambos os jogadores precisam pressionar o botão A para iniciar

- **Placar Atualizado**: Sistema de pontuação até 10 pontos

## 🚀 Como Executar

### 1. Configuração Inicial

Conecte as duas BitDogLab via UART conforme diagrama acima

Carregue o código do host em uma placa e do client na outra

Alimente ambas as placas

### 2. Iniciando o Jogo
Placa Host: Pressione o botão A para indicar prontidão

Placa Client: Pressione o botão A para indicar prontidão

Quando ambas as placas estiverem prontas, o jogo iniciará automaticamente

### 3. Controles
Host (placa 1): Move o joystick para controlar a raquete inferior

Client (placa 2): Move o joystick para controlar a raquete superior

Botão A: Usado para confirmar prontidão no menu e no game over

## 📁 Estrutura dos Arquivos
```text
pong-battle/
├── host.py          # Código do servidor (lógica principal)
├── client.py        # Código do cliente (replica o estado)
└── README.txt       # Este arquivo
```

## 🎯 Lógica do Jogo

### Máquina de Estados:
- **MENU**: Aguarda ambos os jogadores pressionarem o botão A

- **PLAYING**: Jogo em andamento com física da bola e colisões

- **GAMEOVER**: Exibe o vencedor, aguarda confirmação para reiniciar

### Comunicação UART:
Host → Client (a cada loop):

```text
estado,posicaoX_bola,posicaoY_bola,posicaoX_raquete_host,placar_host,placar_client
```

Client → Host (a cada loop):

```text
posicaoX_raquete_client,pronto
```
### Física do Jogo:
Bola com velocidade constante (2 pixels/frame)

Colisão com paredes laterais (rebate horizontal)

Colisão com raquetes (rebate vertical)

Pontuação quando a bola ultrapassa a raquete adversária

Reinício da bola após ponto com delay de 500ms

## 📝 Observações Técnicas
Inversão de Tela no Client: A coordenada Y é invertida (HEIGHT - Y) para que a visualização faça sentido da perspectiva do client

Pull-up Interno: Os botões são configurados com pull-up interno (estado HIGH em repouso)

Jammer: O código do host possui um gerador de ruído no GPIO4 para testes de circuito

Sincronização: O client apenas replica o estado enviado pelo host, mantendo a consistência

## 📚 Bibliotecas Necessárias
machine: Para controle de hardware (Pin, ADC, I2C, UART)

utime: Para delays e temporização

urandom: Para geração de números aleatórios (host)

ssd1306 ou sh1107: Para controle do display OLED

math: Para cálculos matemáticos (opcional)

