import pygame
import socket
import json
import threading
import chess
import time

# Configurações de rede
HOST = '127.0.0.1'
PORT = 65432

class ClienteXadrezMultiplayer:
    def __init__(self):
        self.socket = None
        self.jogador_id = None
        self.cor = None
        self.meu_turno = False
        self.conectado = False
        self.board = chess.Board()
        
        # Configurações do pygame
        pygame.init()
        self.WIDTH = 1000
        self.HEIGHT = 800
        self.screen = pygame.display.set_mode([self.WIDTH, self.HEIGHT])
        pygame.display.set_caption('Xadrez Multiplayer')
        
        # Fontes
        self.font = pygame.font.Font('freesansbold.ttf', 20)
        self.medium_font = pygame.font.Font('freesansbold.ttf', 40)
        self.big_font = pygame.font.Font('freesansbold.ttf', 50)
        
        # Timer
        self.timer = pygame.time.Clock()
        self.fps = 60
        
        # Variáveis do jogo
        self.selection = 100
        self.valid_moves = []
        self.game_over = False
        self.winner = ''
        self.ultimo_movimento = ''
        self.turno_atual_servidor = 0
        
        # Carregar imagens das peças
        self.carregar_imagens()
        
        # Thread para receber mensagens do servidor
        self.thread_receber = None
        
    def carregar_imagens(self):
        # Carregar imagens das peças (usando as mesmas do jogo original)
        self.black_queen = pygame.image.load("images/black_queen.png")
        self.black_queen = pygame.transform.scale(self.black_queen, (80, 80))
        self.black_queen_small = pygame.transform.scale(self.black_queen, (45, 45))
        
        self.black_king = pygame.image.load("images/black_king.png")
        self.black_king = pygame.transform.scale(self.black_king, (80, 80))
        self.black_king_small = pygame.transform.scale(self.black_king, (45, 45))
        
        self.black_rook = pygame.image.load("images/black_rook.png")
        self.black_rook = pygame.transform.scale(self.black_rook, (80, 80))
        self.black_rook_small = pygame.transform.scale(self.black_rook, (45, 45))
        
        self.black_bishop = pygame.image.load("images/black_bishop.png")
        self.black_bishop = pygame.transform.scale(self.black_bishop, (80, 80))
        self.black_bishop_small = pygame.transform.scale(self.black_bishop, (45, 45))
        
        self.black_knight = pygame.image.load("images/black_knight.png")
        self.black_knight = pygame.transform.scale(self.black_knight, (80, 80))
        self.black_knight_small = pygame.transform.scale(self.black_knight, (45, 45))
        
        self.black_pawn = pygame.image.load("images/black_pawn.png")
        self.black_pawn = pygame.transform.scale(self.black_pawn, (65, 65))
        self.black_pawn_small = pygame.transform.scale(self.black_pawn, (45, 45))
        
        self.white_queen = pygame.image.load("images/white_queen.png")
        self.white_queen = pygame.transform.scale(self.white_queen, (80, 80))
        self.white_queen_small = pygame.transform.scale(self.white_queen, (45, 45))
        
        self.white_king = pygame.image.load("images/white_king.png")
        self.white_king = pygame.transform.scale(self.white_king, (80, 80))
        self.white_king_small = pygame.transform.scale(self.white_king, (45, 45))
        
        self.white_rook = pygame.image.load("images/white_rook.png")
        self.white_rook = pygame.transform.scale(self.white_rook, (80, 80))
        self.white_rook_small = pygame.transform.scale(self.white_rook, (45, 45))
        
        self.white_bishop = pygame.image.load("images/white_bishop.png")
        self.white_bishop = pygame.transform.scale(self.white_bishop, (80, 80))
        self.white_bishop_small = pygame.transform.scale(self.white_bishop, (45, 45))
        
        self.white_knight = pygame.image.load("images/white_knight.png")
        self.white_knight = pygame.transform.scale(self.white_knight, (80, 80))
        self.white_knight_small = pygame.transform.scale(self.white_knight, (45, 45))
        
        self.white_pawn = pygame.image.load("images/white_pawn.png")
        self.white_pawn = pygame.transform.scale(self.white_pawn, (65, 65))
        self.white_pawn_small = pygame.transform.scale(self.white_pawn, (45, 45))
        
        # Listas de imagens
        self.white_images = [self.white_pawn, self.white_queen, self.white_king,
                            self.white_knight, self.white_rook, self.white_bishop]
        self.small_white_images = [self.white_pawn_small, self.white_queen_small, self.white_king_small, 
                                  self.white_knight_small, self.white_rook_small, self.white_bishop_small]
        
        self.black_images = [self.black_pawn, self.black_queen, self.black_king,
                            self.black_knight, self.black_rook, self.black_bishop]
        self.small_black_images = [self.black_pawn_small, self.black_queen_small, self.black_king_small,
                                  self.black_knight_small, self.black_rook_small, self.black_bishop_small]
        
        self.piece_list = ['pawn', 'queen', 'king', 'knight', 'rook', 'bishop']
    
    def conectar_servidor(self):
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((HOST, PORT))
            self.conectado = True
            
            # Inicia thread para receber mensagens
            self.thread_receber = threading.Thread(target=self.receber_mensagens)
            self.thread_receber.daemon = True
            self.thread_receber.start()
            
            print("Conectado ao servidor!")
            return True
        except Exception as e:
            print(f"Erro ao conectar: {e}")
            return False
    
    def receber_mensagens(self):
        while self.conectado:
            try:
                data = self.socket.recv(1024).decode('utf-8')
                if not data:
                    break
                
                msg = json.loads(data)
                self.processar_mensagem_servidor(msg)
                
            except Exception as e:
                print(f"Erro ao receber mensagem: {e}")
                break
        
        self.conectado = False
    
    def processar_mensagem_servidor(self, msg):
        tipo = msg.get('tipo')
        
        if tipo == 'conexao':
            self.jogador_id = msg.get('jogador_id')
            self.cor = msg.get('cor')
            print(f"Conectado como jogador {self.jogador_id} ({self.cor})")
            
        elif tipo == 'inicio_jogo':
            self.board = chess.Board(msg.get('tabuleiro'))
            self.meu_turno = msg.get('seu_turno')
            print("Jogo iniciado!")
            print(f"Você é {self.cor} - {'Seu turno!' if self.meu_turno else 'Aguarde o oponente'}")
            
        elif tipo == 'movimento_valido':
            # Atualiza o tabuleiro local
            movimento = msg.get('movimento')
            move = chess.Move.from_uci(movimento)
            self.board.push(move)
            
            self.meu_turno = msg.get('seu_turno')
            self.turno_atual_servidor = msg.get('turno_atual', 0)
            self.ultimo_movimento = movimento
            resultado = msg.get('resultado')
            
            print(f"Movimento realizado: {movimento}")
            print(f"Seu turno: {'Sim' if self.meu_turno else 'Não'}")
            
            if resultado:
                self.game_over = True
                self.winner = resultado
                print(f"Fim do jogo: {resultado}")
            
        elif tipo == 'erro':
            print(f"Erro: {msg.get('mensagem')}")
            
        elif tipo == 'fim_jogo':
            self.game_over = True
            self.winner = msg.get('resultado')
            print(f"Fim do jogo: {self.winner}")
    
    def enviar_movimento(self, movimento):
        if not self.conectado or not self.meu_turno:
            print(f"Não é seu turno ou não está conectado. Seu turno: {self.meu_turno}")
            return False
        
        msg = {
            'tipo': 'movimento',
            'movimento': movimento
        }
        
        try:
            self.socket.sendall(json.dumps(msg).encode())
            print(f"Movimento enviado: {movimento}")
            return True
        except Exception as e:
            print(f"Erro ao enviar movimento: {e}")
            return False
    
    def coordenadas_para_uci(self, inicio, fim):
        # Converte coordenadas do pygame para notação UCI
        colunas = 'abcdefgh'
        linhas = '87654321'
        
        inicio_col = colunas[inicio[0]]
        inicio_linha = linhas[inicio[1]]
        fim_col = colunas[fim[0]]
        fim_linha = linhas[fim[1]]
        
        return f"{inicio_col}{inicio_linha}{fim_col}{fim_linha}"
    
    def obter_movimentos_validos(self, square):
        """Obtém os movimentos válidos para uma peça específica"""
        moves = []
        for move in self.board.legal_moves:
            if move.from_square == square:
                moves.append(move.to_square)
        return moves
    
    def verificar_movimento_valido(self, movimento):
        """Verifica se um movimento é válido e retorna detalhes"""
        try:
            move = chess.Move.from_uci(movimento)
            is_legal = move in self.board.legal_moves
            print(f"Verificando movimento: {movimento}")
            print(f"Movimento é legal: {is_legal}")
            print(f"Movimentos legais disponíveis: {[str(m) for m in self.board.legal_moves]}")
            return is_legal
        except ValueError as e:
            print(f"Erro ao verificar movimento {movimento}: {e}")
            return False
    
    def desenhar_movimentos_validos(self):
        """Desenha bolinhas nos movimentos válidos"""
        if self.selection != 100 and self.meu_turno:
            square = chess.square(self.selection % 8, 7 - self.selection // 8)
            valid_moves = self.obter_movimentos_validos(square)
            
            print(f"Movimentos válidos para peça em {self.selection}: {valid_moves}")
            
            for move_square in valid_moves:
                file = chess.square_file(move_square)
                rank = chess.square_rank(move_square)
                x = file * 100 + 50
                y = (7 - rank) * 100 + 50
                
                # Desenha bolinha verde para movimentos válidos
                pygame.draw.circle(self.screen, 'green', (x, y), 15)
                pygame.draw.circle(self.screen, 'dark green', (x, y), 15, 2)
    
    def desenhar_tabuleiro(self):
        # Desenha o tabuleiro baseado no estado atual do chess.Board
        for i in range(32):
            column = i % 4
            row = i // 4
            if row % 2 == 0:
                pygame.draw.rect(self.screen, 'light gray', [
                                 600 - (column * 200), row * 100, 100, 100])
            else:
                pygame.draw.rect(self.screen, 'light gray', [
                                 700 - (column * 200), row * 100, 100, 100])
        
        pygame.draw.rect(self.screen, 'gray', [0, 800, self.WIDTH, 100])
        pygame.draw.rect(self.screen, 'gold', [0, 800, self.WIDTH, 100], 5)
        pygame.draw.rect(self.screen, 'gold', [800, 0, 200, self.HEIGHT], 5)
        
        # Informações do jogador
        info_jogador = f"Você: {self.cor.upper()}" if self.cor else "Conectando..."
        self.screen.blit(self.font.render(info_jogador, True, 'black'), (20, 810))
        
        # Status do jogo
        if not self.conectado:
            status = "Conectando ao servidor..."
        elif self.game_over:
            status = f"Fim do jogo: {self.winner}"
        elif self.meu_turno:
            status = "SEU TURNO!"
        else:
            status = "Aguardando oponente..."
        
        self.screen.blit(self.big_font.render(status, True, 'black'), (20, 840))
        
        # Último movimento
        if self.ultimo_movimento:
            self.screen.blit(self.font.render(f"Último: {self.ultimo_movimento}", True, 'black'), (20, 870))
        
        # Desenha linhas do tabuleiro
        for i in range(9):
            pygame.draw.line(self.screen, 'black', (0, 100 * i), (800, 100 * i), 2)
            pygame.draw.line(self.screen, 'black', (100 * i, 0), (100 * i, 800), 2)
        
        self.screen.blit(self.medium_font.render('DESISTIR', True, 'black'), (810, 830))
    
    def desenhar_pecas(self):
        # Desenha as peças baseado no estado atual do chess.Board
        for square in chess.SQUARES:
            piece = self.board.piece_at(square)
            if piece is not None:
                file = chess.square_file(square)
                rank = chess.square_rank(square)
                x = file * 100 + 10
                y = (7 - rank) * 100 + 10  # Inverte a rank para o pygame
                
                # Determina qual imagem usar
                if piece.color == chess.WHITE:
                    if piece.piece_type == chess.PAWN:
                        self.screen.blit(self.white_pawn, (x + 12, y + 20))
                    elif piece.piece_type == chess.QUEEN:
                        self.screen.blit(self.white_queen, (x, y))
                    elif piece.piece_type == chess.KING:
                        self.screen.blit(self.white_king, (x, y))
                    elif piece.piece_type == chess.ROOK:
                        self.screen.blit(self.white_rook, (x, y))
                    elif piece.piece_type == chess.BISHOP:
                        self.screen.blit(self.white_bishop, (x, y))
                    elif piece.piece_type == chess.KNIGHT:
                        self.screen.blit(self.white_knight, (x, y))
                else:
                    if piece.piece_type == chess.PAWN:
                        self.screen.blit(self.black_pawn, (x + 12, y + 20))
                    elif piece.piece_type == chess.QUEEN:
                        self.screen.blit(self.black_queen, (x, y))
                    elif piece.piece_type == chess.KING:
                        self.screen.blit(self.black_king, (x, y))
                    elif piece.piece_type == chess.ROOK:
                        self.screen.blit(self.black_rook, (x, y))
                    elif piece.piece_type == chess.BISHOP:
                        self.screen.blit(self.black_bishop, (x, y))
                    elif piece.piece_type == chess.KNIGHT:
                        self.screen.blit(self.black_knight, (x, y))
    
    def desenhar_selecao(self):
        if self.selection != 100:
            # Desenha retângulo ao redor da peça selecionada
            x = (self.selection % 8) * 100
            y = (self.selection // 8) * 100
            pygame.draw.rect(self.screen, 'red', [x, y, 100, 100], 2)
    
    def executar(self):
        # Conecta ao servidor
        if not self.conectar_servidor():
            print("Falha ao conectar ao servidor!")
            return
        
        # Variáveis para seleção de peças
        peca_selecionada = None
        posicao_inicial = None
        
        run = True
        while run:
            self.timer.tick(self.fps)
            
            self.screen.fill('dark gray')
            self.desenhar_tabuleiro()
            self.desenhar_pecas()
            self.desenhar_selecao()
            self.desenhar_movimentos_validos()  # Adiciona indicação de movimentos válidos
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    run = False
                
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if not self.conectado or self.game_over:
                        continue
                    
                    x_coord = event.pos[0] // 100
                    y_coord = event.pos[1] // 100
                    
                    # Verifica se clicou no botão de desistir
                    if x_coord >= 8 and y_coord >= 8:
                        if self.conectado:
                            msg = {'tipo': 'desistir'}
                            self.socket.sendall(json.dumps(msg).encode())
                        continue
                    
                    # Verifica se clicou no tabuleiro
                    if 0 <= x_coord <= 7 and 0 <= y_coord <= 7:
                        square = chess.square(x_coord, 7 - y_coord)  # Converte para notação chess
                        piece = self.board.piece_at(square)
                        
                        # Prioriza tentar mover se já houver peça selecionada
                        if self.meu_turno and peca_selecionada is not None and posicao_inicial is not None:
                            posicao_final = (x_coord, y_coord)
                            movimento = self.coordenadas_para_uci(posicao_inicial, posicao_final)
                            
                            print(f"Tentando movimento: {movimento}")
                            print(f"Posição inicial: {posicao_inicial}")
                            print(f"Posição final: {posicao_final}")
                            print(f"Peça selecionada: {peca_selecionada}")
                            
                            if self.verificar_movimento_valido(movimento):
                                print(f"Movimento válido, enviando para servidor: {movimento}")
                                if self.enviar_movimento(movimento):
                                    peca_selecionada = None
                                    posicao_inicial = None
                                    self.selection = 100
                                    print("Movimento enviado com sucesso!")
                                else:
                                    print("Falha ao enviar movimento para servidor")
                            else:
                                print(f"Movimento inválido: {movimento}")
                                # Se clicou em uma peça da mesma cor, troca a seleção
                                if piece is not None and (
                                    (self.cor == 'brancas' and piece.color == chess.WHITE) or
                                    (self.cor == 'pretas' and piece.color == chess.BLACK)
                                ):
                                    peca_selecionada = square
                                    posicao_inicial = (x_coord, y_coord)
                                    self.selection = y_coord * 8 + x_coord
                                    print(f"Seleção trocada para ({x_coord}, {y_coord})")
                                # Caso contrário, mantém a seleção atual para nova tentativa
                        
                        # Se não há peça selecionada, tenta selecionar uma peça do próprio jogador
                        elif self.meu_turno and piece is not None:
                            if (self.cor == 'brancas' and piece.color == chess.WHITE) or \
                               (self.cor == 'pretas' and piece.color == chess.BLACK):
                                peca_selecionada = square
                                posicao_inicial = (x_coord, y_coord)
                                self.selection = y_coord * 8 + x_coord
                                print(f"Peça selecionada em ({x_coord}, {y_coord})")
            
            pygame.display.flip()
        
        if self.conectado:
            self.socket.close()
        pygame.quit()

if __name__ == "__main__":
    cliente = ClienteXadrezMultiplayer()
    cliente.executar() 