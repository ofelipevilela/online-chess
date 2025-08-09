# Xadrez Multiplayer - Sistema de Rede

Este projeto implementa um jogo de xadrez multiplayer onde dois jogadores podem se conectar via rede e jogar alternadamente. O servidor agora possui uma interface de “Espectador” embutida que mostra a partida em tempo real, sem permitir jogadas.

## Arquivos do Sistema

### Servidor
- `servidor_xadrez.py` – Servidor principal que gerencia o jogo e exibe a interface de espectador

### Cliente
- `cliente_xadrez.py` – Cliente gráfico para cada jogador

## Como Usar

### 1. Iniciar o Servidor (com Espectador)

No terminal:

```bash
python servidor_xadrez.py
```

O servidor irá:
- Abrir a janela “Servidor - Espectador Xadrez”
- Aguardar conexões na porta 65432
- Aceitar até 2 jogadores
- Gerenciar o estado do jogo e validar movimentos
- Controlar turnos

### 2. Conectar os Clientes (Jogadores)

Em terminais separados, execute o cliente para cada jogador:

**Jogador 1:**
```bash
python cliente_xadrez_multiplayer.py
```

**Jogador 2:**
```bash
python cliente_xadrez_multiplayer.py
```

### 3. Jogar

- O primeiro jogador a conectar será as **brancas**
- O segundo jogador será as **pretas**
- Os jogadores jogam alternadamente e apenas o jogador do turno atual pode mover peças
- O servidor valida todos os movimentos

## Modo Espectador (no Servidor)

- A interface abre automaticamente ao iniciar o servidor.
- O tabuleiro inicia sem peças.
- Quando 1 jogador entra, aparecem apenas as peças brancas.
- Quando o 2º jogador entra, aparecem também as peças pretas.
- A interface mostra o número de jogadores conectados e de quem é o turno (quando o jogo está ativo).
- Não há interação: a janela é somente para visualização das jogadas.

## Funcionalidades

### Servidor
- ✅ Interface de espectador em tempo real (somente visualização)
- ✅ Gerencia múltiplas conexões
- ✅ Valida movimentos de xadrez
- ✅ Controla turnos dos jogadores
- ✅ Detecta fim de jogo (xeque-mate, empate, etc.)
- ✅ Permite desistência

### Cliente
- ✅ Interface gráfica completa
- ✅ Conexão automática ao servidor
- ✅ Sincronização em tempo real
- ✅ Seleção visual de peças e indicação de movimentos válidos
- ✅ Botão de desistência
- ✅ Status do jogo em tempo real

## Protocolo de Comunicação

O servidor e cliente se comunicam usando JSON:

### Mensagens do Servidor para Cliente:
```json
{
  "tipo": "conexao",
  "jogador_id": 0,
  "cor": "brancas"
}
```

```json
{
  "tipo": "inicio_jogo",
  "tabuleiro": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
  "seu_turno": true
}
```

```json
{
  "tipo": "movimento_valido",
  "movimento": "e2e4",
  "tabuleiro": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1",
  "seu_turno": false,
  "turno_atual": 1,
  "resultado": null
}
```

### Mensagens do Cliente para Servidor:
```json
{
  "tipo": "movimento",
  "movimento": "e2e4"
}
```

```json
{
  "tipo": "desistir"
}
```

## Configuração de Rede

Padrão:
- **Host**: 127.0.0.1 (localhost)
- **Porta**: 65432

Para jogar em rede local:
1. Modifique o `HOST` no servidor para `'0.0.0.0'`
2. Modifique o `HOST` no cliente para o IP do servidor
3. Garanta que a porta 65432 está liberada no firewall

## Dependências

```bash
pip install pygame
pip install chess
```

## Estrutura do Projeto

```
trabalho_redes-2/
├── servidor_xadrez.py            # Servidor multiplayer + UI de espectador
├── cliente_xadrez.py             # Cliente gráfico
├── images/                       # Imagens das peças
│   ├── white_*.png
│   └── black_*.png
└── README_MULTIPLAYER.md         # Este arquivo
```

## Como Jogar (resumo)

1. Inicie o servidor (abre o espectador automaticamente)
2. Conecte o Jogador 1 (brancas)
3. Conecte o Jogador 2 (pretas)
4. Jogue alternando turnos; o servidor valida e sincroniza o estado

## Solução de Problemas

### Erro de Conexão
- Verifique se o servidor está rodando
- Confirme se a porta 65432 está livre
- Verifique o firewall

### Movimentos Não Funcionam
- Certifique-se de que é seu turno
- Verifique se o movimento é legal
- Aguarde a resposta do servidor

### Imagens Não Carregam
- Verifique se a pasta `images/` existe
- Confirme se todas as imagens estão presentes

## Desenvolvimento

Para modificar o sistema:
1. Protocolo JSON: ajuste mensagens no cliente/servidor
2. Interface do cliente: edite desenho e interações
3. Regras: ajuste a validação no servidor

## Licença

Projeto para fins educacionais de redes de computadores.
