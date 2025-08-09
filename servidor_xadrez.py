import socket
import threading
import chess
import json
import time
import pygame

class ServidorXadrez:
    def __init__(self, host='127.0.0.1', port=65432):
        self.host = host
        self.port = port
        self.jogadores = []  # Lista de conexões dos jogadores
        self.board = chess.Board()
        self.turno_atual = 0  # 0 = brancas, 1 = pretas
        self.jogo_ativo = False
        self.lock = threading.Lock()
        self.ui_thread = None
        self._ui_deve_rodar = True

    def iniciar_ui_espectador(self):
        def ui_loop():
            pygame.init()
            width, height = 900, 860
            screen = pygame.display.set_mode((width, height))
            pygame.display.set_caption('Servidor - Espectador Xadrez')
            clock = pygame.time.Clock()

            # Carregar imagens
            def carregar_img(path, size):
                img = pygame.image.load(path)
                return pygame.transform.scale(img, size)

            white_pawn = carregar_img("images/white_pawn.png", (65, 65))
            white_queen = carregar_img("images/white_queen.png", (80, 80))
            white_king = carregar_img("images/white_king.png", (80, 80))
            white_rook = carregar_img("images/white_rook.png", (80, 80))
            white_bishop = carregar_img("images/white_bishop.png", (80, 80))
            white_knight = carregar_img("images/white_knight.png", (80, 80))

            black_pawn = carregar_img("images/black_pawn.png", (65, 65))
            black_queen = carregar_img("images/black_queen.png", (80, 80))
            black_king = carregar_img("images/black_king.png", (80, 80))
            black_rook = carregar_img("images/black_rook.png", (80, 80))
            black_bishop = carregar_img("images/black_bishop.png", (80, 80))
            black_knight = carregar_img("images/black_knight.png", (80, 80))

            font = pygame.font.Font('freesansbold.ttf', 22)
            big_font = pygame.font.Font('freesansbold.ttf', 28)

            def desenhar_tabuleiro(surface):
                surface.fill((64, 64, 64))
                # Área do tabuleiro 800x800 em (0,0)
                for row in range(8):
                    for col in range(8):
                        color = (220, 220, 220) if (row + col) % 2 == 0 else (180, 180, 180)
                        pygame.draw.rect(surface, color, (col * 100, row * 100, 100, 100))
                pygame.draw.rect(surface, (212, 175, 55), (0, 0, 800, 800), 4)

                # Painel inferior
                pygame.draw.rect(surface, (200, 200, 200), (0, 800, 900, 60))
                pygame.draw.rect(surface, (212, 175, 55), (0, 800, 900, 60), 3)

            def desenhar_pecas(surface):
                with self.lock:
                    jogadores_conectados = len(self.jogadores)
                    board_snapshot = self.board.copy()
                    turno_local = self.turno_atual
                    jogo_ativo = self.jogo_ativo

                for square in chess.SQUARES:
                    piece = board_snapshot.piece_at(square)
                    if piece is None:
                        continue

                    # Regras de exibição por quantidade de jogadores
                    if piece.color == chess.WHITE and jogadores_conectados < 1:
                        continue
                    if piece.color == chess.BLACK and jogadores_conectados < 2:
                        continue

                    file = chess.square_file(square)
                    rank = chess.square_rank(square)
                    x = file * 100 + 10
                    y = (7 - rank) * 100 + 10

                    if piece.color == chess.WHITE:
                        if piece.piece_type == chess.PAWN:
                            surface.blit(white_pawn, (x + 12, y + 20))
                        elif piece.piece_type == chess.QUEEN:
                            surface.blit(white_queen, (x, y))
                        elif piece.piece_type == chess.KING:
                            surface.blit(white_king, (x, y))
                        elif piece.piece_type == chess.ROOK:
                            surface.blit(white_rook, (x, y))
                        elif piece.piece_type == chess.BISHOP:
                            surface.blit(white_bishop, (x, y))
                        elif piece.piece_type == chess.KNIGHT:
                            surface.blit(white_knight, (x, y))
                    else:
                        if piece.piece_type == chess.PAWN:
                            surface.blit(black_pawn, (x + 12, y + 20))
                        elif piece.piece_type == chess.QUEEN:
                            surface.blit(black_queen, (x, y))
                        elif piece.piece_type == chess.KING:
                            surface.blit(black_king, (x, y))
                        elif piece.piece_type == chess.ROOK:
                            surface.blit(black_rook, (x, y))
                        elif piece.piece_type == chess.BISHOP:
                            surface.blit(black_bishop, (x, y))
                        elif piece.piece_type == chess.KNIGHT:
                            surface.blit(black_knight, (x, y))

                # Status
                with self.lock:
                    jogadores_conectados = len(self.jogadores)
                    turno_local = self.turno_atual
                    jogo_ativo = self.jogo_ativo
                    fen = self.board.fen()

                status_esq = f"Jogadores: {jogadores_conectados}/2"
                if jogo_ativo:
                    status_dir = f"Turno: {'BRANCAS' if turno_local == 0 else 'PRETAS'}"
                else:
                    status_dir = "Aguardando jogo..."

                screen.blit(big_font.render('ESPECTADOR - Servidor', True, (0, 0, 0)), (10, 805))
                screen.blit(font.render(status_esq, True, (0, 0, 0)), (10, 835))
                screen.blit(font.render(status_dir, True, (0, 0, 0)), (220, 835))

            while self._ui_deve_rodar:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self._ui_deve_rodar = False
                        break

                desenhar_tabuleiro(screen)
                desenhar_pecas(screen)
                pygame.display.flip()
                clock.tick(30)

            pygame.quit()

        self.ui_thread = threading.Thread(target=ui_loop, daemon=True)
        self.ui_thread.start()
        
    def iniciar(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind((self.host, self.port))
            s.listen(5)
            print(f"Servidor iniciado em {self.host}:{self.port}")
            print("Aguardando jogadores...")
            # Inicia a UI do espectador
            try:
                self.iniciar_ui_espectador()
                print("UI de espectador iniciada")
            except Exception as e:
                print(f"Falha ao iniciar UI de espectador: {e}")
            
            while True:
                conn, addr = s.accept()
                print(f"Nova conexão de {addr}")
                
                if len(self.jogadores) < 2:
                    # Aceita o jogador
                    jogador_id = len(self.jogadores)
                    self.jogadores.append(conn)
                    
                    # Envia informações iniciais para o jogador
                    info_inicial = {
                        'tipo': 'conexao',
                        'jogador_id': jogador_id,
                        'cor': 'brancas' if jogador_id == 0 else 'pretas'
                    }
                    conn.sendall(json.dumps(info_inicial).encode())
                    print(f"Jogador {jogador_id} ({'brancas' if jogador_id == 0 else 'pretas'}) conectado")
                    
                    # Inicia thread para gerenciar o jogador
                    thread = threading.Thread(target=self.gerenciar_jogador, args=(conn, jogador_id))
                    thread.daemon = True
                    thread.start()
                    
                    # Se temos 2 jogadores, inicia o jogo
                    if len(self.jogadores) == 2:
                        print(f"2 jogadores conectados! Iniciando jogo...")
                        print(f"Jogador 0 = Brancas")
                        print(f"Jogador 1 = Pretas")
                        self.iniciar_jogo()
                else:
                    # Sala cheia
                    conn.sendall(json.dumps({'tipo': 'erro', 'mensagem': 'Sala cheia'}).encode())
                    conn.close()
                    print("Tentativa de conexão rejeitada - sala cheia")
    
    def iniciar_jogo(self):
        with self.lock:
            self.jogo_ativo = True
            self.board = chess.Board()
            self.turno_atual = 0
            
            print("=== JOGO INICIADO ===")
            print(f"Tabuleiro inicial: {self.board.fen()}")
            print(f"Jogador 0 = Brancas (primeiro)")
            print(f"Jogador 1 = Pretas (segundo)")
            
            # Notifica todos os jogadores que o jogo começou
            for i, conn in enumerate(self.jogadores):
                try:
                    msg = {
                        'tipo': 'inicio_jogo',
                        'tabuleiro': self.board.fen(),
                        'seu_turno': i == 0
                    }
                    conn.sendall(json.dumps(msg).encode())
                    print(f"Jogador {i} ({'brancas' if i == 0 else 'pretas'}) - Seu turno: {i == 0}")
                except Exception as e:
                    print(f"Erro ao enviar início para jogador {i}: {e}")
            
            print("Jogo iniciado!")
    
    def gerenciar_jogador(self, conn, jogador_id):
        try:
            while True:
                data = conn.recv(1024).decode('utf-8')
                if not data:
                    break
                
                try:
                    msg = json.loads(data)
                    print(f"Recebido de jogador {jogador_id} ({'brancas' if jogador_id == 0 else 'pretas'}): {msg}")
                    self.processar_mensagem(msg, conn, jogador_id)
                except json.JSONDecodeError:
                    print(f"Erro ao decodificar mensagem: {data}")
                    
        except Exception as e:
            print(f"Erro na conexão do jogador {jogador_id}: {e}")
        finally:
            self.desconectar_jogador(jogador_id)
    
    def processar_mensagem(self, msg, conn, jogador_id):
        tipo = msg.get('tipo')
        
        if tipo == 'movimento':
            self.processar_movimento(msg, conn, jogador_id)
        elif tipo == 'desistir':
            self.processar_desistencia(jogador_id)
    
    def processar_movimento(self, msg, conn, jogador_id):
        with self.lock:
            if not self.jogo_ativo:
                print("Jogo não está ativo")
                return
            
            # Verifica se é o turno do jogador
            if jogador_id != self.turno_atual:
                resposta = {
                    'tipo': 'erro',
                    'mensagem': 'Não é seu turno'
                }
                conn.sendall(json.dumps(resposta).encode())
                print(f"Jogador {jogador_id} ({'brancas' if jogador_id == 0 else 'pretas'}) tentou jogar fora do turno")
                return
            
            movimento = msg.get('movimento')
            print(f"Processando movimento {movimento} do jogador {jogador_id} ({'brancas' if jogador_id == 0 else 'pretas'})")
            print(f"Turno atual antes: {'brancas' if self.turno_atual == 0 else 'pretas'}")
            
            try:
                move = chess.Move.from_uci(movimento)
                
                if move in self.board.legal_moves:
                    # Executa o movimento
                    self.board.push(move)
                    
                    # Verifica se o jogo terminou
                    resultado = self.verificar_fim_jogo()
                    
                    # Alterna o turno
                    self.turno_atual = 1 - self.turno_atual
                    
                    print(f"Movimento válido: {movimento}")
                    print(f"Novo turno: {'brancas' if self.turno_atual == 0 else 'pretas'}")
                    print(f"Tabuleiro: {self.board.fen()}")
                    
                    # Envia resposta para todos os jogadores
                    resposta = {
                        'tipo': 'movimento_valido',
                        'movimento': movimento,
                        'tabuleiro': self.board.fen(),
                        'turno_atual': self.turno_atual,
                        'resultado': resultado
                    }
                    
                    print(f"Resposta base: {resposta}")
                    
                    # Envia para todos os jogadores
                    for i, player_conn in enumerate(self.jogadores):
                        try:
                            # Ajusta o 'seu_turno' para cada jogador específico
                            resposta_individual = resposta.copy()
                            resposta_individual['seu_turno'] = (self.turno_atual == i)
                            print(f"Enviando para jogador {i} ({'brancas' if i == 0 else 'pretas'}): {resposta_individual}")
                            player_conn.sendall(json.dumps(resposta_individual).encode())
                            print(f"Mensagem enviada para jogador {i} ({'brancas' if i == 0 else 'pretas'}): seu_turno = {resposta_individual['seu_turno']}")
                        except Exception as e:
                            print(f"Erro ao enviar para jogador {i}: {e}")
                    
                    if resultado:
                        self.jogo_ativo = False
                        print(f"Jogo terminado: {resultado}")
                        
                else:
                    resposta = {
                        'tipo': 'erro',
                        'mensagem': 'Movimento ilegal'
                    }
                    conn.sendall(json.dumps(resposta).encode())
                    print(f"Movimento ilegal: {movimento}")
                    
            except Exception as e:
                resposta = {
                    'tipo': 'erro',
                    'mensagem': f'Erro no movimento: {str(e)}'
                }
                conn.sendall(json.dumps(resposta).encode())
                print(f"Erro no movimento: {e}")
    
    def processar_desistencia(self, jogador_id):
        with self.lock:
            vencedor = 1 - jogador_id
            resultado = f"Jogador {jogador_id} desistiu. Jogador {vencedor} venceu!"
            
            resposta = {
                'tipo': 'fim_jogo',
                'resultado': resultado,
                'vencedor': vencedor
            }
            
            self.enviar_para_todos(resposta)
            self.jogo_ativo = False
            print(f"Jogador {jogador_id} desistiu")
    
    def verificar_fim_jogo(self):
        if self.board.is_checkmate():
            return "Xeque-mate!"
        elif self.board.is_stalemate():
            return "Empate por afogamento!"
        elif self.board.is_insufficient_material():
            return "Empate por material insuficiente!"
        elif self.board.is_check():
            return "Xeque!"
        return None
    
    def enviar_para_todos(self, mensagem):
        for i, conn in enumerate(self.jogadores):
            try:
                conn.sendall(json.dumps(mensagem).encode())
                print(f"Mensagem enviada para jogador {i}")
            except Exception as e:
                print(f"Erro ao enviar para jogador {i}: {e}")
    
    def desconectar_jogador(self, jogador_id):
        with self.lock:
            if jogador_id < len(self.jogadores):
                try:
                    self.jogadores[jogador_id].close()
                except:
                    pass
                
                # Remove o jogador da lista
                if jogador_id < len(self.jogadores):
                    self.jogadores.pop(jogador_id)
                
                print(f"Jogador {jogador_id} desconectado")
                
                # Se não há jogadores suficientes, para o jogo
                if len(self.jogadores) < 2:
                    self.jogo_ativo = False
                    print("Jogo interrompido - jogadores insuficientes")

if __name__ == "__main__":
    servidor = ServidorXadrez()
    servidor.iniciar() 