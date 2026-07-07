from machine import Pin, ADC, I2C, UART
import utime
import ssd1306  # Troque para sh1107 se for o seu display

WIDTH = 128
HEIGHT = 64
i2c = I2C(1, scl=Pin(3), sda=Pin(2), freq=1000000)
display = ssd1306.SSD1306_I2C(WIDTH, HEIGHT, i2c)

uart = UART(0, baudrate=115200, tx=Pin(0), rx=Pin(1))
joy_x = ADC(Pin(27))
btn_a = Pin(10, Pin.IN, Pin.PULL_UP) # Botão A para "OK"

# Máquina de Estados (Quem dita as regras é o Host)
STATE_MENU = 0
STATE_PLAYING = 1
STATE_GAMEOVER = 2

state = STATE_MENU
last_state = STATE_MENU
client_ready = 0

PADDLE_WIDTH = 25
PADDLE_HEIGHT = 4
BALL_SIZE = 3
MAX_SCORE = 10

client_paddle_x = (WIDTH - PADDLE_WIDTH) // 2
host_paddle_x = (WIDTH - PADDLE_WIDTH) // 2
ball_x = WIDTH // 2
ball_y = HEIGHT // 2
score_host = 0
score_client = 0

while True:
    # 1. Lê Joystick local
    try:
        raw_joy = joy_x.read_u16()
        client_paddle_x = int((raw_joy / 65535) * (WIDTH - PADDLE_WIDTH))
    except:
        pass

    # 2. Lê Botão A (Pressionado = LOW)
    if not btn_a.value():
        client_ready = 1

    # Desmarca o "OK" automaticamente sempre que a tela do jogo muda (Ex: Saiu do Menu pro Jogo)
    if state != last_state:
        client_ready = 0
        last_state = state

    # 3. Envia os dados locais para o Host (X e status de Pronto)
    packet_to_send = f"{client_paddle_x},{client_ready}\n"
    uart.write(packet_to_send.encode())

    # 4. Recebe o estado global ditado pelo Host
    latest_data = None
    while uart.any():
        latest_data = uart.readline()
       
    if latest_data:
        try:
            data_str = latest_data.decode('utf-8').strip()
            parts = data_str.split(',')
           
            # Pacote: state, bx, by, hx, score_host, score_client
            if len(parts) == 6:
                s = int(parts[0])
                bx = int(parts[1])
                by = HEIGHT - int(parts[2]) - BALL_SIZE # Inversão Matemática de Tela!
                hx = int(parts[3])
                sh = int(parts[4])
                sc = int(parts[5])
               
                state = s
                if -20 <= bx <= WIDTH + 20: ball_x = bx
                if -20 <= by <= HEIGHT + 20: ball_y = by
                if 0 <= hx <= WIDTH: host_paddle_x = hx
               
                score_host = sh
                score_client = sc
        except:
            pass

    # ==========================================
    # RENDERIZAÇÃO ESTILO ATARI (Visão Client)
    # ==========================================
    display.fill(0)
   
    if state == STATE_MENU:
        display.rect(0, 0, 128, 64, 1) # Borda retrô
        display.text("P O N G", 36, 12, 1)
        display.hline(20, 24, 88, 1)
        if client_ready:
            display.text("Aguardando...", 16, 40, 1)
        else:
            display.text("Pressione [A]", 12, 40, 1)
           
    elif state == STATE_PLAYING:
        # Rede tracejada no meio da quadra
        for x in range(0, 128, 8):
            display.hline(x, 32, 4, 1)
       
        # Placar In-Game (Host no topo, Client embaixo na visão do Client)
        display.text(str(score_host), 10, 16, 1)
        display.text(str(score_client), 10, 40, 1)
       
        display.fill_rect(client_paddle_x, HEIGHT - PADDLE_HEIGHT, PADDLE_WIDTH, PADDLE_HEIGHT, 1)
        display.fill_rect(host_paddle_x, 0, PADDLE_WIDTH, PADDLE_HEIGHT, 1)
        display.fill_rect(ball_x, ball_y, BALL_SIZE, BALL_SIZE, 1)
       
    elif state == STATE_GAMEOVER:
        display.rect(0, 0, 128, 64, 1)
        display.text("FIM DE JOGO", 20, 10, 1)
        # O Client exibe a sua pontuação primeiro à esquerda para fazer sentido
        display.text(f"Placar: {score_client} x {score_host}", 10, 26, 1)
       
        if score_client >= MAX_SCORE:
            display.text("VOCE VENCEU!", 16, 44, 1)
        else:
            display.text("RIVAL VENCEU!", 12, 44, 1)

    display.show()
    utime.sleep_ms(20)