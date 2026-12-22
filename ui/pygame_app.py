import pygame

from engine.board import BLACK, EMPTY, WHITE, Board

CELL = 40
TOP = 50


class GomokuApp:
    def __init__(self) -> None:
        self.board = Board()
        self.size_px = self.board.size * CELL

    def draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        screen.fill((235, 204, 150))

        # Thanh trạng thái phía trên
        if self.board.winner == BLACK:
            msg = "Đen thắng! (R: chơi lại)"
        elif self.board.winner == WHITE:
            msg = "Trắng thắng! (R: chơi lại)"
        elif self.board.is_draw:
            msg = "Hòa! (R: chơi lại)"
        else:
            turn = "Đen" if self.board.current_player == BLACK else "Trắng"
            msg = f"Lượt: {turn}  |  U: Undo  |  R: Reset"
        screen.blit(font.render(msg, True, (40, 30, 20)), (12, 14))

        # Lưới ô vuông 15x15
        for i in range(self.board.size + 1):
            p = i * CELL
            pygame.draw.line(screen, (90, 60, 30), (p, TOP), (p, TOP + self.size_px))
            pygame.draw.line(screen, (90, 60, 30), (0, TOP + p), (self.size_px, TOP + p))

        # Quân cờ đặt trong ô vuông
        last = self.board.move_history[-1] if self.board.move_history else None
        for r in range(self.board.size):
            for c in range(self.board.size):
                piece = self.board.grid[r, c]
                if piece == EMPTY:
                    continue
                center = (c * CELL + CELL // 2, TOP + r * CELL + CELL // 2)
                color = (25, 25, 25) if piece == BLACK else (245, 245, 245)
                pygame.draw.circle(screen, color, center, CELL // 2 - 4)
                if last == (r, c):
                    pygame.draw.circle(screen, (220, 40, 40), center, 5)

        pygame.display.flip()

    def run(self) -> None:
        pygame.init()
        screen = pygame.display.set_mode((self.size_px, TOP + self.size_px))
        pygame.display.set_caption("Caro 15x15 (PvP)")
        font = pygame.font.SysFont("segoe ui,arial", 20)
        clock = pygame.time.Clock()

        running = True
        while running:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    running = False
                elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    x, y = e.pos
                    if y >= TOP:
                        self.board.make_move((y - TOP) // CELL, x // CELL)
                elif e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_u:
                        self.board.undo_move()
                    elif e.key == pygame.K_r:
                        self.board.reset()

            self.draw(screen, font)
            clock.tick(60)

        pygame.quit()
