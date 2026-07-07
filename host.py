from machine import Pin, ADC, I2C, UART
import utime
import urandom
import ssd1306 # Troque para sh1107 se for o seu display

# 1. Configuracoes de Hardware
WIDTH = 128
HEIGHT = 64
i2c = I2C(1, scl=Pin(3), sda=Pin(2), freq=1000000)
display = ssd1306.SSD1306_I2C(WIDTH, HEIGHT, i2c)

uart = UART(0, baudrate=115200, tx=Pin(0), rx=Pin(1))
joy_x = ADC(Pin(27))
btn_a = Pin(10, Pin.IN, Pin.PULL_UP) # Botao A para dar "OK"
noise_pin = Pin(4, Pin.OUT) # Aciona a base de Q1 (jammer)

# ==========================================
# MAQUINA DE ESTADOS DO JOGO
# ==========================================
STATE_MENU = 0
STATE_PLAYING = 1
STATE_GAMEOVER = 2

state = STATE_MENU
host_ready = 0
client_ready = 0

# Parametros do Jogo
PADDLE_WIDTH = 25
PADDLE_HEIGHT = 4
BALL_SIZE = 3
MAX_SCORE = 10

host_paddle_x = (WIDTH - PADDLE_WIDTH) // 2
client_paddle_x = (WIDTH - PADDLE_WIDTH) // 2
ball_x = WIDTH // 2
ball_y = HEIGHT // 2
ball_dx = 2
ball_dy = 2
score_host = 0
score_client = 0

def reset_ball():
    global ball_x, ball_y, ball_dx, ball_dy
    ball_x = WIDTH // 2
    ball_y = HEIGHT // 2
    ball_dy = -ball_dy

while True:
    # 1. Le Joystick local
    try:
        raw_joy = joy_x.read_u16()
        host_paddle_x = int((raw_joy / 65535) * (WIDTH - PADDLE_WIDTH))
    except:
        pass

    # 2. Le Botao A (Ativo em LOW devido ao Pull-up)
    if not btn_a.value():
        host_ready = 1

    # 3. Pulso de ruido para o circuito jammer (uma vez por iteracao)
    noise_pin.value(urandom.choice([0, 1]))

    # 4. Comunicacao via UART (Recebe dados do Client)
    latest_data = None
    while uart.any():
        latest_data = uart.readline()

    if latest_data:
        try:
            data_str = latest_data.decode('utf-8').strip()
            parts = data_str.split(',')
            # Novo protocolo recebe o OK do cliente: client_x, client_ready
            if len(parts) == 2:
                cx, cr = int(parts[0]), int(parts[1])
                if 0 <= cx <= WIDTH:
                    client_paddle_x = cx
                client_ready = cr
        except:
            pass

    # ==========================================
    # LOGICA DE ESTADOS (O Cerebro do Jogo)
    # ==========================================
    if state == STATE_MENU:
        # So comeca o jogo se as DUAS placas derem OK
        if host_ready and client_ready:
            state = STATE_PLAYING
            score_host = 0
            score_client = 0
            reset_ball()
            host_ready = 0

    elif state == STATE_PLAYING:
        ball_x += ball_dx
        ball_y += ball_dy

        # Colisao nas paredes laterais
        if ball_x <= 0 or ball_x >= (WIDTH - BALL_SIZE):
            ball_dx = -ball_dx

        # Colisao Raquete Host (Baixo)
        if ball_y >= (HEIGHT - PADDLE_HEIGHT - BALL_SIZE):
            if host_paddle_x <= ball_x <= (host_paddle_x + PADDLE_WIDTH):
                ball_dy = -abs(ball_dy)
                ball_y = HEIGHT - PADDLE_HEIGHT - BALL_SIZE
            elif ball_y >= HEIGHT:
                score_client += 1
                reset_ball()
                utime.sleep_ms(500)

        # Colisao Raquete Client (Cima)
        elif ball_y <= PADDLE_HEIGHT:
            if client_paddle_x <= ball_x <= (client_paddle_x + PADDLE_WIDTH):
                ball_dy = abs(ball_dy)
                ball_y = PADDLE_HEIGHT
            elif ball_y <= 0:
                score_host += 1
                reset_ball()
                utime.sleep_ms(500)

        # Condicao de Vitoria
        if score_host >= MAX_SCORE or score_client >= MAX_SCORE:
            state = STATE_GAMEOVER
            host_ready = 0
            client_ready = 0

    elif state == STATE_GAMEOVER:
        # Espera ambos darem OK para voltar ao menu
        if host_ready and client_ready:
            state = STATE_MENU
            host_ready = 0

    # 5. Transmissao do Estado Global para o Cliente
    packet = f"{state},{ball_x},{ball_y},{host_paddle_x},{score_host},{score_client}\n"
    uart.write(packet.encode())

    # ==========================================
    # RENDERIZACAO ESTILO ATARI (Visao Host)
    # ==========================================
    display.fill(0)

    if state == STATE_MENU:
        display.rect(0, 0, 128, 64, 1)
        display.text("P O N G", 36, 12, 1)
        display.hline(20, 24, 88, 1)
        
        if host_ready:
            display.text("Aguardando...", 16, 40, 1)
        else:
            display.text("Pressione [A]", 12, 40, 1)

    elif state == STATE_PLAYING:
        for x in range(0, 128, 8):
            display.hline(x, 32, 4, 1)

        display.text(str(score_client), 10, 16, 1)
        display.text(str(score_host), 10, 40, 1)

        display.fill_rect(host_paddle_x, HEIGHT - PADDLE_HEIGHT, PADDLE_WIDTH, PADDLE_HEIGHT, 1)
        display.fill_rect(client_paddle_x, 0, PADDLE_WIDTH, PADDLE_HEIGHT, 1)
        display.fill_rect(ball_x, ball_y, BALL_SIZE, BALL_SIZE, 1)

    elif state == STATE_GAMEOVER:
        display.rect(0, 0, 128, 64, 1)
        display.text("FIM DE JOGO", 20, 10, 1)
        display.text(f"Placar: {score_host} x {score_client}", 10, 26, 1)

        if score_host >= MAX_SCORE:
            display.text("VENCEU!", 35, 44, 1)
        else:
            display.text("RIVAL VENCEU!", 12, 44, 1)

    display.show()
    utime.sleep_ms(20)