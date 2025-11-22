import pygame
import sys

# --- 定数設定 ---
# 画面サイズ
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# 色の定義 (RGB)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (50, 50, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 50)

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

# --- メイン関数 ---

def main():
    # Pygameの初期化
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("シンプルブロック崩し by Gemini")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 36) # スコア表示用フォント

    # スプライトグループの作成（管理を楽にするため）
    all_sprites = pygame.sprite.Group()
    block_list = pygame.sprite.Group()

    # パドルとボールの生成
    paddle = Paddle()
    all_sprites.add(paddle)
    ball = Ball()
    all_sprites.add(ball)

    # ブロックの生成と配置
    block_width = SCREEN_WIDTH // BLOCK_COLS
    for row in range(BLOCK_ROWS):
        for col in range(BLOCK_COLS):
            # 列によって色を変える
            color = RED if row < 2 else GREEN
            # ブロック間に少し隙間(padding)を入れる計算
            block = Block(col * block_width + 2, row * BLOCK_HEIGHT + 50 + 2, block_width - 4, BLOCK_HEIGHT - 4, color)
            block_list.add(block)
            all_sprites.add(block)

    score = 0
    game_over = False
    
    # === ゲームループ ===
    running = True
    while running:
        # 1. イベント処理（キー入力や閉じるボタン）
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        if not game_over:
            # 2. ゲーム状態の更新
            all_sprites.update()

            # ボールが下に落ちた（ゲームオーバー判定）
            if ball.rect.bottom > SCREEN_HEIGHT:
                game_over = True

            # ボールとパドルの衝突判定
            if pygame.sprite.collide_rect(ball, paddle):
                # パドルの上半分に当たった時のみ反射させる（簡易的なめり込み防止）
                if ball.rect.bottom < paddle.rect.centery + 5 and ball.change_y > 0:
                    ball.change_y *= -1
            
            # ボールとブロックの衝突判定
            # spritecollideは衝突したブロックのリストを返し、Trueを指定するとそのブロックを削除する
            blocks_hit_list = pygame.sprite.spritecollide(ball, block_list, True)
            
            if len(blocks_hit_list) > 0:
                score += len(blocks_hit_list) * 10
                # ブロックに当たったらY方向（上下）の動きを反転
                ball.change_y *= -1
                # 全ブロック破壊判定
                if len(block_list) == 0:
                    game_over = True
                    score_text = font.render(f"CLEAR! SCORE: {score}", True, WHITE)


        # 3. 描画処理
        screen.fill(BLACK) # 背景を黒で塗りつぶす
        
        if game_over:
            # ゲーム終了時の表示
            if len(block_list) == 0:
                text = "GAME CLEAR!"
                color = GREEN
            else:
                text = "GAME OVER"
                color = RED
            
            game_over_text = font.render(text, True, color)
            text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2))
            screen.blit(game_over_text, text_rect)
            
        else:
            # ゲーム中の描画
            all_sprites.draw(screen)
            # スコア表示
            score_text = font.render(f"Score: {score}", True, WHITE)
            screen.blit(score_text, [10, 10])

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