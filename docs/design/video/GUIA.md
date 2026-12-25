# Vídeo do Nebula: decisões e guia para refazer ou ajustar

Este guia é para um agente (ou pessoa) que vai continuar o vídeo sem ter acompanhado a conversa. Ele traz o que foi decidido, por quê, e como refazer cada parte. Situação em 23/12/2026.

> **Filme final:** não é o desta pasta. É `video/nebula-reels/output/final.mp4` (2 min 22 s, com a Almofala real); veja `video/nebula-reels/PLAN.md`. Este guia descreve a versão em Python (v5); os tempos e arquivos abaixo são dela.

> **Fora deste repositório:** os arquivos grandes (nuvens `.npz` e `.laz`, vídeos). Estão no Google Drive do autor, na pasta **`Nebula - vídeo e modelo de Almofala`**, em Meu Drive; o `.npz` é gerado pelo código. Veja `HANDOFF.md` para localizar a pasta e retomar o trabalho. Os logos em `logos/` pertencem às instituições e não são cobertos pela licença do projeto. As fontes mantêm as licenças próprias, em `fonts/`.

## 1. O que é

- **Produto:** Reels promocional e explicativo do **Nebula**, software de nuvem de pontos de Eugênio Moreira (repositório `eugeniomoreira-iaud/project-nebula`).
- **Formato:** 1080 × 1920, 30 quadros por segundo, H.264. Duração da v5: cerca de 2 min 18 s.
- **Método:** tudo é desenhado por código (Python, C e ffmpeg). Não há editor de vídeo, banco de imagens nem IA generativa de imagem.
- **Storyboard:** artefato "Nebula: storyboard do vídeo", https://claude.ai/artifact/P4BHiNukGhJVWLuhq881QN (privado; página Reels com 24 quadros e página "Versões: estudo" com as três propostas estudadas para o quadro 18).

| Arquivo entregue | Conteúdo | Situação |
|---|---|---|
| `Nebula-completo-v5.mp4` | Vídeo inteiro com a igreja de Almofala sintética e a espiral invertida | Última versão desta pasta |
| `Nebula-completo-v4.mp4` | Mesmo roteiro, com a igreja genérica | Superado |
| `Nebula-releases-logo-teste-1.mp4` | Teste da passagem direta | Aprovado e usado na v4 e na v5 |
| `Nebula-completo-v3.mp4` | Vídeo inteiro no roteiro anterior, com a igreja entre os releases e o símbolo | Superado |
| `Nebula-versoes-teste-4b.mp4` | Variante: o pontilhado vira a espiral | Guardada como alternativa |
| `Nebula-completo-v1.mp4` e `v2` | Montagens anteriores | Superadas |

Rodar `./monta.sh tudo` gera a v5.

## 2. Decisões do cliente (não mudar sem perguntar)

1. **Abertura:** o contexto da documentação de construções existentes, depois "cada ponto é uma medida". Não começar por "a nuvem não cabe na memória".
2. **A igreja é só ilustração.** Nunca citar número de pontos, medidas ou outros dados reais da igreja.
3. **Paleta turquesa do LInA**, no lugar do azul do Nebula. A troca vale para o vídeo; o repositório do Nebula não foi alterado.
4. **Dizer que o projeto é aberto e está em evolução constante.**
5. **Mostrar mais funções** (render e registro inclusive) e uma **lista** das que não são detalhadas.
6. **Gravação de tela é secundária:** poucos segundos. Em 25/12/2026 o cliente a retirou do filme final.
7. **Tags:** pequenas, sempre no canto superior esquerdo, em JetBrains Mono, com fio embaixo.
8. **Final:** a explicação termina e os logos aparecem em **tela cheia, fundo branco**, em sequência, **agrupados por responsabilidade**. Sem barra de logos.
9. **Títulos dos cartões de logos não são tags:** fonte pesada, pequena, centralizada, sem fio.
10. **Curvas de movimento sempre.** Nada linear ou seco.
11. **Texto palavra por palavra**, no ritmo da narração.
12. **Transição para o símbolo** (seção 6): **direta, dos releases ao símbolo, sem passar pela igreja.** Cada ponto do símbolo é um ponto só. Ele cresce **ao mesmo tempo** que se aglomera, com rotação e espiral no centro.
13. **Não mostrar as versões com a igreja repartida em camadas:** ficou confuso. Usar o infográfico de pontos da seção 7.
14. **Evitar cortes secos entre cenas com a igreja.** O cliente achou abruptos os cortes em torno de "reduzir custa detalhe". Os quadros 1 a 7 são um só movimento.
15. **A ordem do texto manda.** As cenas se adaptam à narração.
16. **Manter todas as cenas.** O cliente já decidiu; não volte a propor cortes.
17. **Na gravação de tela a narração faz uma pausa.** Sem título, com a gravação grande.
18. **Ler quadros-chave antes de entregar** qualquer versão definitiva.

## 3. Decisões de projeto e seus motivos

- **"Octree" na fala, sempre explicada na mesma frase.** Pedido do cliente.
- **"O que mudou", e não "o que se moveu".** O M3C2 mede distância entre superfícies; isso não prova movimento.
- **Sem número de versões na fala.** Ficaria velho em semanas.
- **"Link na bio"**, e não o endereço do GitHub: link não é clicável no Reels.
- **JetBrains Mono nas tags** foge do modelo dos posts do LInA, que usa Outfit 800. É uma exceção pedida pelo cliente. O sistema proíbe essa fonte em títulos e parágrafos.
- **Continuidade no início:** cada cena de N01 a N06 começa no último quadro da anterior. Em N03 a linha varre a fachada e depois volta, devolvendo o detalhe em "a nuvem pode ser maior que a memória". Em N05 os blocos se recolhem e a igreja só acende onde a câmera do desenho enxerga.
- **Emendas de N06 e N08:** a função `cena` do `film4.py` faz as duas terminarem no primeiro quadro da cena seguinte. Por isso, se N07 ou N09 mudar, renderize também N06 ou N08.
- **Continuidade:** de N07 a N13 a igreja não sai da tela. A câmera de cada cena parte de onde a anterior parou.
- **Pontilhado como transição** só quando o fundo muda de cor. Vem da textura das capas do LInA.

## 4. Sistema visual

**Cores**

| Nome | Hex | Variável | Uso |
|---|---|---|---|
| turquesa-tinta | `#14322E` | `TT` | fundo do problema e da lista; texto sobre claro |
| turquesa-fundo | `#2F6A62` | `TF` | fundo da tecnologia e do final; tags sobre creme |
| turquesa | `#64B6AC` | `TQ` | quadrado do símbolo |
| creme | `#FAF5C6` | `CR` | fundo das funções; texto sobre escuro |
| damasco | `#FDD692` | `DA` | tags sobre escuro, palavra em curso, arestas |
| ferro | `#A81F0D` | `FE` | corte, pares, trajeto |
| areia | `#E1CE7A` | `AR` | solo na classificação |

Pares a evitar em texto e fundo: ferro com turquesa, turquesa com creme, areia com creme, damasco com areia, turquesa-fundo com ferro.

**Tipografia**

| Elemento | Fonte | Corpo |
|---|---|---|
| Título de cena | Outfit ExtraBold | 92 px (124 na abertura, 104 em "blocos") |
| Tag | JetBrains Mono Bold, caixa alta | 26 px, a 150 px do topo |
| Etiqueta com ícone | Outfit Light, ícone Phosphor | 36 px |
| Título dos logos | Outfit Black | 42 px |
| Nome "nebula" | Roboto Slab Bold, minúsculas | 190 px |

Margem lateral de 80 px. O fundo leva o padrão de linhas do LInA (`t2/pad_*.png`).

**Movimento** (funções em `k.py`)

| Curva | Uso |
|---|---|
| `CAM`, `IO` | câmera e percursos: aceleram e freiam |
| `FLOW` | partículas: chegada longa |
| `oe` | entrada de texto e fios (saída exponencial) |
| `spr(t, z, w)` | mola: objetos que pousam. `z` entre 0,7 e 0,8 |
| `IN` | saídas: aceleram e duram menos que as entradas |

Cor e opacidade nunca usam mola. Cada palavra entra em damasco, com leve desfoque, e assenta na cor final. A duração estimada por palavra é `0,15 s + 0,052 s por letra` (classe `Words`).

## 5. Roteiro novo: narração e storyboard casados

**Situação:** o texto da narração está em vigor. Os tempos são os do storyboard de 24 quadros e do `Nebula-completo-v5.mp4`; os do filme final estão em `video/nebula-reels/PLAN.md`. Os tempos são estimados, a 2,5 palavras por segundo. A narração gravada vai definir os finais.

**Ordem de montagem:** N01 a N15, depois N17, N18 e N16. A numeração não é contínua: N17 é a espiral, N18 é a transição e N16 são os logos.

| Quadro | Tempo (s) | Na tela | Narração | Cena |
|---|---|---|---|---|
| 1 | 0 a 9 | Documentar construções existentes | Nos últimos anos, nuvens de pontos têm se consolidado como ponto de partida para documentar construções existentes, sobretudo as de valor cultural. | N01 |
| 2 | 9 a 15 | Cada ponto é uma medida | Nelas, cada ponto é uma medida, e um único edifício pode reunir bilhões. | N01 |
| 3 | 15 a 24 | A nuvem não cabe na memória | É aí que surge o impasse: quanto mais completo o levantamento, mais difícil é abri-lo. A nuvem não cabe na memória do computador, | N02 |
| 4 | 24 a 31 | Reduzir antes de olhar custa detalhe | e a saída costuma ser reduzi-la. O detalhe se perde antes mesmo de alguém olhar. | N03 |
| 5 | 31 a 36 | A nuvem pode ser maior que a memória | O Nebula parte da ideia oposta: a nuvem pode ser maior que a memória. | N03 |
| 6 | 36 a 45 | Octree: cada cubo se divide em oito | Todos os pontos ficam no disco, em uma octree: um cubo dividido em oito, e cada parte ocupada, em mais oito. | N04 |
| 7 | 45 a 52 | Só carrega o que a câmera vê | Assim, ele carrega só os blocos que a câmera vê, com mais detalhe perto e menos longe. | N05 |
| 8 | 52 a 58 | Escrito em Rust, usa todos os núcleos | E, escrito em Rust, processa tudo com eficiência, usando todos os núcleos do processador. | N06 |
| 9 | 58 a 69 | Juntar levantamentos diferentes | Com a nuvem inteira à mão, o trabalho começa. Você junta levantamentos de laser, drone e SLAM: marca os pares, e o ajuste fino é automático. | N07 |
| 10 | 69 a 73 | Cortar e medir | Corta o edifício e mede por dentro. | N08 |
| 11 | 73 a 77 | Separar construção, solo e vegetação | Separa a construção do solo e da vegetação. | N09 |
| 12 | 77 a 82 | Ver o que mudou entre duas datas | Compara duas datas e vê o que mudou. | N10 |
| 13 | 82 a 86 | Extrair a ortofoto | Extrai a ortofoto para o desenho. | N11 |
| 14 | 86 a 95 | Renderizar a nuvem | E, na hora de apresentar, renderiza a própria nuvem: com sol e sombra, em raio X, como ilustração, | N12 |
| 15 | 95 a 100 | Criar o voo de câmera | ou em um voo de câmera. | N13 |
| 16 | 100 a 105 | Isto é só uma parte | Isso é só uma parte do que ele já faz. | N14 |
| 17 | 105 a 112 | Gravação de tela | Pausa. Só a música e a gravação de tela. | N15 |
| 18 | 112 a 118 | Livre, aberto e em evolução | O projeto é livre, de código aberto, e evolui a cada versão. | N17 |
| 19 | 118 a 119 | Transição: a espiral gira | Sem narração. Só música. | N18 |
| 20 | 119 a 121 | Transição: a espiral vira o símbolo | Sem narração. Só música. | N18 |
| 21 | 121 a 131 | Baixe, teste e conte o que falhou | Baixe, teste e conte o que falhou: é assim que ele melhora. O link está na bio. | N18 |
| 22 | 131 a 133 | Logos: Desenvolvimento | Sem narração. A música continua. | N16 |
| 23 | 133 a 135 | Logos: Programa | Sem narração. A música continua. | N16 |
| 24 | 135 a 138 | Logos: Apoio | Sem narração. A música continua. | N16 |

**Decisões deste texto**

- Abre com o contexto da documentação, e não mais com "Cada ponto é uma medida", que virou a segunda frase e o segundo quadro.
- "Este é o Nebula, em uso" saiu. No lugar, a narração faz uma pausa, e a gravação de tela ocupa quase toda a tela.
- "Octree" e "Rust" entram na fala e na tela. Rust aparece ligado ao uso de todos os núcleos: o ganho principal vem da octree, não da linguagem.
- "Bilhões" se refere ao levantamento. Não prometa desempenho nessa escala.
- Todas as cenas anteriores foram mantidas.

**Logos:** Desenvolvimento = LInA e UFC. Programa = Documenta Ceará e Cientista Chefe. Apoio = Secretaria da Cultura do Ceará e FUNCAP. No filme final, por decisão do cliente em 25/12/2026, "Programa" passa a "Realização", e a ordem, de cima para baixo, é: UFC e LInA; Cientista Chefe e Documenta Ceará; Secretaria da Cultura e FUNCAP. **Falta confirmar** as regras de marca do Governo do Ceará e da FUNCAP.

## 6. A transição para o símbolo (`direta4.py`)

**Pedido:** a espiral dos releases vira o símbolo do Nebula, sem passar pela igreja. Cada ponto da espiral é um disco do símbolo, e as quantidades coincidem. Crescimento e aglomeração são simultâneos, com rotação e uma leve espiral no centro.

**Como funciona** (classe `Dir`)

1. Os 903 discos do símbolo são lidos de `assets/nebula-512.svg` (centro, raio e opacidade).
2. A espiral tem 845 pontos. Os 58 que faltam nascem da **divisão dos 14 releases**: oito a mais de cada um dos seis principais e o restante das correções.
3. Cada ponto recebe um disco de destino pela menor soma de distâncias (`linear_sum_assignment`), para que os caminhos se cruzem pouco.
4. Um único parâmetro `e`, de 0 a 1 por ponto, governa **posição e raio ao mesmo tempo**. A cor vai de turquesa (ou damasco, nos releases) a branco.
5. O conjunto gira 1,5π. Uma torção extra, forte só perto do centro, cresce e se desfaz antes do pouso.
6. Aos 3,0 s (`TD`) entra o símbolo exato. A troca é invisível, porque os discos já estão no lugar. O quadrado turquesa cresce por trás, encolhe e dá lugar ao nome.

| Para mudar | Onde |
|---|---|
| Duração da transição | `TD` |
| Quantidade de giro | `PHI` |
| Força da espiral | `2.5` em `tw` |
| Alcance da espiral a partir do centro | `rho/235.`, no fim de `st` |
| Ritmo do crescimento | curva de `e` em `st` |
| Atraso entre a borda e o centro | `s.dl` e `s.sp` |
| Início do convite | `t0` das palavras em `SD` |
| Entrada de "Link na bio" e do branco | `CH` e `tw` em `SD` |

**Situação:** aprovada pelo cliente. Não altere sem pedido.

**O que já deu errado aqui:** formar cada disco com um aglomerado de poeira (rejeitado); crescer em etapas, depois de fundir (rejeitado); passar de novo pela igreja entre os releases e o símbolo (retirado a pedido). A versão antiga, que parte da igreja, continua em `morf.py`, porque o símbolo, o nome e o pontilhado branco ainda são desenhados por ela.

## 7. A espiral das versões (`versoes4.py`)

**Pedido do cliente:** infográfico abstrato, no lugar da igreja em camadas. A espiral surge completa, com todos os pontos iguais. Depois os releases aparecem um por um, maiores e de outra cor, e afastam os vizinhos. Sem ondas claras. Releases em ritmo rápido.

**Como funciona**

1. Cada ponto é uma mudança registrada no código: 845 no total. A ordem vai do **centro (antigas) para a borda (novas)**, a pedido do cliente, em espiral de girassol (ângulo áureo). Lê-se como crescimento.
2. Todos os pontos surgem juntos, com raio de 5,4 px, em turquesa.
3. A partir de 2,6 s, em "evolui a cada versão", os 14 releases viram discos em damasco. Os seis principais (0.1 a 0.6) têm 44 px de raio e o número dentro; as oito correções têm 16 px, sem número.
4. O afastamento é uma simulação de colisão (`simula`): cada ponto tende à sua posição original, guarda distância dos vizinhos e sai da frente dos discos.
5. Aos 5,3 s, começa a transição da seção 6, a partir da posição exata de cada ponto.

| Para mudar | Onde |
|---|---|
| Ritmo dos releases | `D_MAJ` e `D_MIN` (intervalo após um principal e após uma correção) |
| Início dos releases | `T_REL` |
| Tamanho dos discos | `44.` e `16.` em `raio` |
| Tamanho dos pontos | `R0` |
| Espaço entre pontos | `dmin` em `simula` |
| Momento de virar símbolo | `te` em `Dir` (`direta4.py`) e em `frame` (`versoes4.py`): mantenha os dois iguais |

**Dados:** lista `VS` e total `NC`, lidos do git em 23/12/2026 (até a 0.6.7). Para atualizar, rode `git rev-list --count <versão>` para cada versão. O símbolo tem 903 discos: os números não são iguais, então não diga na narração que cada mudança vira um disco. O total não aparece na tela, porque muda toda semana.

**Variante guardada (4b):** o pontilhado da cena anterior deixa uma grade de 845 pontos, que gira e se fecha na espiral. O código está em `versoes.py` (`python3 versoes.py g`), no ritmo antigo. Não foi levada para a v5.

**Já rejeitado:** igreja em camadas; espiral que cresce do centro com ondas claras; pontos de tamanhos diferentes; releases lentos. Anéis e linha do tempo foram estudados e não escolhidos.

```bash
python3 direta4.py r                # espiral e transição -> mv/N17.mp4 e mv/N18.mp4
python3 direta4.py s 0.5 1.5 2.9    # quadros da transição, em SEGUNDOS -> t2/v/d01500.jpg
```

## 8. Como rodar

O código está na pasta `codigo/` do artefato deste guia e no arquivo `nebula-video-codigo.zip`. Mantenha a estrutura de pastas.

Requisitos: Linux, `gcc`, `ffmpeg`, Python 3 com `numpy`, `opencv-python`, `pillow` e `scipy`. Cerca de 8 GB de memória. Execute sempre de dentro da pasta.

```bash
./monta.sh prepara      # compila splat.c e gera cloud.npz (~770 MB, ~20 s)
./monta.sh cena 07      # renderiza uma cena em mv/N07.mp4
./monta.sh cena 18      # renderiza a espiral (N17) e a transição (N18)
./monta.sh junta        # une as cenas, gera a trilha e grava Nebula-completo.mp4
./monta.sh tudo         # faz tudo, uma cena por vez (cerca de 1 h)
```

Para testar sem renderizar a cena inteira:

```bash
python3 film4.py 7 .2 .5 .8        # quadros em FRAÇÕES da duração -> t2/v/n07_0200.jpg
python3 direta4.py s 1.5 2.9       # transição: quadros em SEGUNDOS -> t2/v/d01500.jpg
python3 sheet.py folha.jpg 4 t2/v/*.jpg
```

Rode no máximo dois processos de cena por vez. Cada um usa de 2 a 3 GB.

| Arquivo | Papel |
|---|---|
| `almofala.py` | gera a igreja do vídeo (45,5 milhões de pontos, com classes) |
| `church.py` | igreja genérica anterior; o `almofala.py` ainda usa as funções do início dela |
| `splat.c`, `r.py` | desenho dos pontos, sombreamento de profundidade e câmera |
| `k.py` | cores, curvas, texto, tag, etiqueta, codificação |
| `film4.py` | **cenas N01 a N16 da v5**: as novas, e as antigas em outro ritmo (classe `Wrap`) |
| `versoes4.py` | espiral das versões, no ritmo do roteiro novo |
| `direta4.py` | **transição direta da espiral ao símbolo** e convite (N17 e N18) |
| `anim.py`, `film2.py`, `film3.py` | desenho das cenas antigas, de onde o `film4.py` parte |
| `morf.py` | desenho do símbolo, do nome e do pontilhado branco; guarda também a transição antiga |
| `versoes.py` | espiral no ritmo antigo e variante 4b (registro) |
| `almofala_video.py`, `exporta.py` | vídeo de teste de Almofala e exportação em LAZ (seção 14) |
| `music.py` | trilha provisória, gerada por código |
| `monta.sh` | comandos |

Os arquivos se carregam pela leitura do texto: `film4.py` lê `film3.py`, que lê `film2.py`; `direta4.py` lê `versoes4.py`, que lê `morf.py`, que lê `film3.py`. Não apague as linhas `f,D=F[w]` (em `film2.py`), `if __name__=='__main__':` (em `film3.py` e `morf.py`) e `# r = cena` (em `versoes4.py`): elas marcam onde a leitura para. O `film4.py` também troca trechos exatos do `film3.py` e para com erro se não os encontrar.

## 9. Receitas de ajuste

- **Mudar um título:** texto passado a `Wrap(...)` ou a `Words(...)` em `film4.py`. `|` força quebra de linha. Depois, renderize a cena e rode `junta`.
- **Mudar o ritmo de uma cena antiga:** a lista `pts` do `Wrap`, com pares (tempo novo, tempo da cena original).
- **Mudar a duração:** nas cenas novas, `dur`. Os movimentos usam segundos absolutos em `V(t, início, fim)`; ajuste-os junto.
- **Tirar uma cena:** remova o número de `ORD` em `monta.sh` e verifique a emenda, porque cada cena começa na câmera da anterior.
- **Sincronizar com a narração:** meça o início de cada palavra no áudio e troque os tempos de `Words.W`, que guarda `(imagem, x, y, início, duração)`. Ajuste `dur` para a cena acompanhar a fala. **A animação segue a voz, e não o contrário.**
- **Colocar a gravação de tela (N15):** em `N14.ov`, no arquivo `film4.py`, desenhe o quadro do vídeo no retângulo de 920 × 1400 px em (80, 250), com cantos de 12 px, no lugar do aviso. Não acelere a gravação.
- **Trocar a igreja pela nuvem real:** grave outro `cloud.npz` com `P` (posições, float32), `C` (cores, uint8), `K` (classe: 0 solo, 1 alvenaria, 2 vegetação, 3 madeira, 4 telhado) e `B` (verdadeiro onde é edifício). Alinhe a fachada em y = 0, voltada para −y, com o eixo em x = 0, o piso em z = 0 e altura próxima de 21 unidades. Fachada, corte, cotas e pares têm posições fixas e vão precisar de ajuste. Remova pessoas da nuvem.
- **Trocar a música:** substitua `mv/trilha.wav` depois de gerada, ou o `music.py`. Use só música com licença.

## 10. Conferência antes de entregar

1. Extraia quadros-chave e **olhe em tamanho grande**, não só em miniatura.
2. Confira cada emenda: 9 quadros antes, o último, o primeiro e 9 depois.
3. Meça a diferença média entre quadros seguidos. Picos isolados são saltos; zeros longos são trechos parados.
4. Nenhum objeto pode cruzar o título. Já aconteceu na cena do registro (N07).
5. Confirme duração, resolução e áudio com `ffprobe`.
6. Confirme que não há dado real da igreja na tela.

## 11. Pendências

**Dependem do cliente**

- ~~Confirmar se o vídeo fica com Almofala sintética ou com a nuvem real do levantamento.~~ Decidido em 24/12/2026: só a Almofala real, na versão em `video/nebula-reels/`. O vídeo desta pasta continua com a sintética.
- Gravar a narração. Depois, acertar os tempos das palavras e das cenas pela voz.
- Confirmar as regras de uso dos logos.

**Problemas conhecidos**

- **Longo para um Reels.** O cliente decidiu manter todas as cenas. A narração gravada definirá a duração final.
- **O Nebula só é citado aos 31 s.** É consequência da abertura escolhida.
- **N04 (octree):** a segunda divisão dos blocos tem linhas demais. Proposta: apagar os blocos que a câmera não vê.
- **Tag a 150 px do topo:** a interface do Instagram pode cobri-la. Teste com um rascunho no celular.
- **Trilha:** provisória, feita por código e não avaliada de ouvido.

## 12. Fatos do Nebula que podem ser citados

Conferidos no repositório em 23/12/2026, na versão 0.6.7. Confira de novo antes de publicar.

- Licença Apache 2.0. Aceita relatos de problemas, mas não contribuições de código.
- Abre LAS, LAZ, E57 e PLY. Guarda a nuvem em blocos no disco e carrega por nível de detalhe.
- Registro por pares e ICP, georreferência, classificação, seções, M3C2, ortofoto.
- Render com sol, sombra, raio X e ilustração; vistas e trajeto de câmera exportados em imagem ou vídeo.
- A maior parte das funções foi testada com dados sintéticos. Não afirme desempenho em nuvens de bilhões de pontos.

## 13. Fontes e licenças

- **Outfit** e **JetBrains Mono:** licença SIL OFL (textos em `fonts/`). **Roboto Slab:** Apache 2.0. **Ícones Phosphor:** MIT.
- **Logos:** pertencem às instituições. Uso só neste vídeo e conforme as regras de cada uma.
- **Referências de estilo:** sistema de design do LInA (posts de Instagram) e repositórios de vídeo explicativo estudados para curvas, ritmo e texto por palavra. O padrão de linhas do fundo foi gerado com o `LinaTexture` do próprio sistema do LInA.

## 14. Modelo da igreja de Almofala (`almofala.py`)

**Situação:** é a igreja da v5. A igreja genérica continua em `church.py`, e as cenas dela, nas versões anteriores do vídeo.

**O que é:** reprodução sintética da Igreja de Nossa Senhora da Conceição de Almofala (Itarema, CE), escrita em código e transformada em nuvem de pontos. **Não é o levantamento.** Serve de ilustração e não pode ser usada como documentação do edifício.

**Referências usadas**

- Fotos do Wikimedia Commons, categoria "Igreja de Nossa Senhora da Conceição de Almofala" (vista geral, lateral direita, frontal e cruzeiro).
- Fotos de drone do levantamento do grupo, no Drive compartilhado (série DJI de 27/08/2025): torre, telhados e vista de topo.
- Vista frontal da nuvem de pontos, na apresentação do artigo 432. Dela saíram as proporções da fachada.
- Fotos do interior: altar-mor e detalhe (Wikimedia Commons) e imagens 360 do percurso do scanner móvel (Drive, `Scan 002`, números 39, 48 e 56).
- Descrição do HPIP (hpip.org/pt/heritage/details/1021): portada e janelas do coro em pedra, portas laterais em arco abatido, frontão com volutas, torre única.

A malha e as nuvens reais passam de 10 MB por arquivo e não puderam ser lidas pela conexão com o Drive. Se estiverem à mão, prefira-as ao modelo sintético.

**Escala e eixos:** 1 unidade ≈ 0,76 m. Fachada em y = 0, voltada para −y; eixo do frontão em x = 0; piso em z = 0; ponta da torre em z = 21. São os eixos da igreja anterior, para reaproveitar as câmeras. As medidas foram lidas de imagens e são aproximadas.

**Como recriar**

```bash
python3 almofala.py 1.05                         # gera almofala.npz (~48 milhões de pontos, ~20 s)
python3 almofala.py 0.4                          # versão leve, para testes
python3 almofala_video.py s 0 2.4 7.5 11         # quadros em SEGUNDOS -> almofala-quadros.jpg
python3 almofala_video.py 0 330 almofala.mp4     # vídeo de teste, 11 s (~5 min)
python3 exporta.py almofala.laz almofala.npz 1   # LAZ para abrir no Nebula (precisa de laspy[lazrs])
```

O número depois de `almofala.py` é a densidade. O resultado é sempre o mesmo, porque os sorteios têm semente fixa.

**Como o modelo é feito**

| Peça | Função no código |
|---|---|
| Fachada, faces da torre, sineira e paredes laterais | `Rel`: o relevo é desenhado como imagem de profundidade e vira pontos com normal calculada |
| Contorno do frontão | lista `H1`; a espessura sai de `espessura` |
| Volutas | `Rel.vol` |
| Portas e janelas de verga curva | `aba` |
| Tambor, lanterna, cúpula, pináculos | `loft`: sólido de faces com perfil (altura, raio) |
| Cimalhas | `mold` |
| Interior: telha-vã, tesouras, coro, bancos, arco-cruzeiro, altar | trecho "interior", com `telhavao`, `viga` e `forro` |
| Telhados | `telha`: capa e canal, com cor e mancha por telha |
| Entorno: praça, rua, cruzeiro, coqueiros, casas | fim do arquivo |

**Limites conhecidos**

- **Interior simplificado.** Corredores laterais e sacristia sem mobiliário; posição das tesouras e dos bancos aproximada.
- **Fundos e lateral esquerda** foram feitos com menos referências.
- **Ornatos simplificados:** relevo sobre a portada, conchas da lanterna e sobrancelhas dos óculos.
- **Entorno genérico**, sem fidelidade à praça.

**No vídeo:** `./monta.sh prepara` gera a nuvem com `almofala.py` e a grava em `cloud.npz`. Têm posição fixa, ligada a esta igreja: N01 (`CM`, o mergulho na fachada), N02 (caixa da memória), N07 (corte em z = 10,15 e pares), N08 (`cap`, em `film3.py`: as faces vermelhas do corte), N10 (`dmap`: manchas da comparação) e N11 (cotas).
