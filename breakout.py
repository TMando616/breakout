import pygame
import sys
import random # ブロックの色をランダムにするために追加

# --- 定数設定 ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# 色の定義 (RGB)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (50, 50, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
YELLOW = (255, 255, 0) # ボタン用

# ゲーム状態の定義
STATE_MENU = 0
STATE_PLAYING = 1
STATE_GAME_OVER = 2

# ゲーム設定
PADDLE_WIDTH = 100
PADDLE_HEIGHT = 15
PADDLE_SPEED = 8
BALL_SIZE = 15
BALL_SPEED_X = 5
BALL_SPEED_Y = -5
BLOCK_ROWS = 5
BLOCK_COLS = 10
BLOCK_HEIGHT = 30

# --- クラス定義 ---

class Paddle(pygame.sprite.Sprite):
    """プレイヤーが操作するパドル"""
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface([PADDLE_WIDTH, PADDLE_HEIGHT])
        self.image.fill(BLUE)
        self.rect = self.image.get_rect()
        # 初期位置（画面下部中央）
        self.rect.x = (SCREEN_WIDTH - PADDLE_WIDTH) // 2
        self.rect.y = SCREEN_HEIGHT - PADDLE_HEIGHT - 20
        self.change_x = 0

    def update(self):
        """パドルの移動処理"""
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.change_x = -PADDLE_SPEED
        elif keys[pygame.K_RIGHT]:
            self.change_x = PADDLE_SPEED
        else:
            self.change_x = 0
            
        self.rect.x += self.change_x

        # 画面外に出ないように制限
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        if self.rect.left < 0:
            self.rect.left = 0

class Ball(pygame.sprite.Sprite):
    """ボール"""
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface([BALL_SIZE, BALL_SIZE])
        self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        # 初期位置（画面中央）
        self.rect.x = SCREEN_WIDTH // 2
        self.rect.y = SCREEN_HEIGHT // 2
        self.change_x = BALL_SPEED_X
        self.change_y = BALL_SPEED_Y

    def update(self):
        """ボールの移動と壁の反射処理"""
        self.rect.x += self.change_x
        self.rect.y += self.change_y

        # 左右の壁で反射
        if self.rect.right >= SCREEN_WIDTH or self.rect.left <= 0:
            self.change_x *= -1
        # 上の壁で反射
        if self.rect.top <= 0:
            self.change_y *= -1

class Block(pygame.sprite.Sprite):
    """壊れるブロック"""
    def __init__(self, x, y, width, height, color):
        super().__init__()
        self.image = pygame.Surface([width, height])
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

# --- ヘルパー関数 ---

def draw_button(screen, text, x, y, w, h, color, font):
    """
    ボタンを描画し、その矩形 (Rect) を返します。
    """
    button_rect = pygame.Rect(x, y, w, h)
    # ボタンの背景を描画
    pygame.draw.rect(screen, color, button_rect)
    
    # テキストを中央に描画
    text_surface = font.render(text, True, BLACK)
    text_rect = text_surface.get_rect(center=button_rect.center)
    screen.blit(text_surface, text_rect)
    
    return button_rect

# --- ゲーム初期化関数 ---

def initialize_game(all_sprites, block_list):
    """
    ゲームの状態（パドル、ボール、ブロック）をリセットし、初期配置します。
    """
    # 既存のスプライトを全て削除
    all_sprites.empty()
    block_list.empty()

    # パドルとボールの生成
    paddle = Paddle()
    all_sprites.add(paddle)
    ball = Ball()
    all_sprites.add(ball)

    # ブロックの生成と配置
    block_width = SCREEN_WIDTH // BLOCK_COLS
    block_colors = [RED, GREEN, BLUE, YELLOW, WHITE] # ブロックの色パターン

    for row in range(BLOCK_ROWS):
        for col in range(BLOCK_COLS):
            # 色は行のインデックスを使って選択
            color = block_colors[row % len(block_colors)] 
            
            # ブロック間に隙間(padding)を入れる計算
            block = Block(col * block_width + 2, row * BLOCK_HEIGHT + 50 + 2, block_width - 4, BLOCK_HEIGHT - 4, color)
            block_list.add(block)
            all_sprites.add(block)

    return paddle, ball, 0 # パドル、ボール、スコア(0)を返す


# --- メイン関数 ---

def main():
    # Pygameの初期化
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("シンプルブロック崩し by Gemini")
    clock = pygame.time.Clock()
    
    # フォントの準備
    font_small = pygame.font.Font(None, 36) 
    font_large = pygame.font.Font(None, 72) # タイトルやゲームオーバー用

    # スプライトグループの作成
    all_sprites = pygame.sprite.Group()
    block_list = pygame.sprite.Group()
    
    # ゲーム状態の初期設定
    game_state = STATE_MENU
    score = 0
    paddle = None
    ball = None
    
    # メニューボタンの矩形を保持する変数
    start_button_rect = None
    restart_button_rect = None

    # === ゲームループ ===
    running = True
    while running:
        # 1. イベント処理（キー入力や閉じるボタン）
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            # マウスボタンクリック時の処理
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = event.pos # クリックされた座標を取得

                # メニュー画面でのクリック処理
                if game_state == STATE_MENU and start_button_rect and start_button_rect.collidepoint(mouse_pos):
                    # スタートボタンが押されたらゲームを開始
                    paddle, ball, score = initialize_game(all_sprites, block_list)
                    game_state = STATE_PLAYING
                
                # ゲームオーバー画面でのクリック処理
                elif game_state == STATE_GAME_OVER and restart_button_rect and restart_button_rect.collidepoint(mouse_pos):
                    # リスタートボタンが押されたらゲームを再初期化して開始
                    paddle, ball, score = initialize_game(all_sprites, block_list)
                    game_state = STATE_PLAYING


        # 2. 描画処理
        screen.fill(BLACK) # 背景を黒で塗りつぶす

        if game_state == STATE_MENU:
            # --- メニュー画面の描画 ---
            
            # タイトル
            title_text = font_large.render("Pygame Block Breaker", True, WHITE)
            title_rect = title_text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/4))
            screen.blit(title_text, title_rect)
            
            # スタートボタン
            start_button_rect = draw_button(
                screen, "START GAME", 
                SCREEN_WIDTH/2 - 150, SCREEN_HEIGHT/2, 
                300, 70, YELLOW, font_small
            )
            
        elif game_state == STATE_PLAYING:
            # --- プレイ中の処理 ---
            
            # ゲーム状態の更新
            all_sprites.update()

            # ボールが下に落ちた（ゲームオーバー判定）
            if ball.rect.bottom > SCREEN_HEIGHT:
                game_state = STATE_GAME_OVER # ゲームオーバーへ移行
                
            # ボールとパドルの衝突判定
            if pygame.sprite.collide_rect(ball, paddle) and ball.change_y > 0:
                ball.change_y *= -1 # 方向転換
                
                # 衝突位置に応じたX方向の速度調整（より本格的に！）
                # パドルの中心からの相対位置を取得 (-PADDLE_WIDTH/2 から +PADDLE_WIDTH/2)
                relative_pos = (ball.rect.centerx - paddle.rect.centerx)
                # 速度を調整（中心でまっすぐ、端に行くほど斜めに）
                ball.change_x = relative_pos * 0.1 
            
            # ボールとブロックの衝突判定
            blocks_hit_list = pygame.sprite.spritecollide(ball, block_list, True)
            
            if len(blocks_hit_list) > 0:
                score += len(blocks_hit_list) * 10
                ball.change_y *= -1 # 方向転換
                
                # 全ブロック破壊判定
                if len(block_list) == 0:
                    game_state = STATE_GAME_OVER # ゲームクリアで終了画面へ

            # ゲーム中の描画
            all_sprites.draw(screen)
            # スコア表示
            score_text = font_small.render(f"Score: {score}", True, WHITE)
            screen.blit(score_text, [10, 10])


        elif game_state == STATE_GAME_OVER:
            # --- ゲームオーバー/クリア画面の描画 ---
            
            if len(block_list) == 0:
                text = "GAME CLEAR!"
                color = GREEN
            else:
                text = "GAME OVER"
                color = RED
            
            # 結果テキスト
            result_text = font_large.render(text, True, color)
            result_rect = result_text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/4))
            screen.blit(result_text, result_rect)

            # 最終スコア表示
            final_score_text = font_small.render(f"FINAL SCORE: {score}", True, WHITE)
            final_score_rect = final_score_text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/4 + 80))
            screen.blit(final_score_text, final_score_rect)
            
            # リスタートボタン
            restart_button_rect = draw_button(
                screen, "RESTART", 
                SCREEN_WIDTH/2 - 150, SCREEN_HEIGHT/2 + 50, 
                300, 70, YELLOW, font_small
            )
            
        # 画面を更新する
        pygame.display.flip()

        # フレームレート設定（60 FPS）
        clock.tick(60)

    # ゲーム終了処理
    pygame.quit()
    sys.exit()

# このファイルを直接実行した時にmain()を呼ぶ
if __name__ == "__main__":
    main()