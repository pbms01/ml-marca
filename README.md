# ML Convergência Digital, marca 2027

Repositório de referência da identidade visual da ML Convergência Digital, sociedade de Mourão e Lai. Aqui ficam os arquivos-mestre vetoriais, as exportações de uso imediato, os tokens de cor e tipografia, o gerador que produz tudo a partir da geometria canônica e o histórico das versões.

![Visão geral da marca](docs/visao-geral.png)

## Conceito

O monograma é uma linha contínua, traçada sem levantar a pena. Ela sobe pela primeira haste do M, desce ao vértice, sobe de novo e desce pela haste que o M partilha com o L, terminando no pé do L. No ponto em que as duas letras se encontram fica o nó de convergência, a única cor de acento da marca. O nó lê-se ao mesmo tempo como neurônio e como nó de rede distribuída, o que liga a marca a IA e a cripto sem recorrer a símbolos de uso comum.

A versão 2027 mantém o princípio da versão 2026 (as duas letras partilham uma haste) e troca a ligadura sólida pela monolinha com nó. O histórico está em [CHANGELOG.md](CHANGELOG.md).

## Arquivos

| Pasta | Conteúdo |
|---|---|
| `svg/` | Mestres vetoriais. Traço e texto já convertidos em contorno, sem dependência de fonte instalada. |
| `png/` | Exportações prontas: assinaturas, monogramas, ícone de app (1024, 512, 192, 180) e favicon (16, 32, 48 e `.ico`). |
| `tokens/` | `tokens.json` (formato W3C Design Tokens) e `ml-tokens.css` com variáveis CSS. |
| `scripts/` | `gerar_marca.py`, que gera `svg/` e `png/` a partir da geometria e dos tokens. |
| `historico/` | Mestres das versões anteriores. |
| `certificados/` | Registros de emissão e provas OpenTimestamps dos certificados emitidos pela ML, com o roteiro de verificação. |

Versões disponíveis em `svg/`:

- `ml-assinatura-horizontal-{claro,escuro}.svg`: monograma, fio e descritor com a linha de atuação (direito · IA · cripto).
- `ml-assinatura-horizontal-simples-{claro,escuro}.svg`: o mesmo, sem a linha de atuação.
- `ml-assinatura-vertical-{claro,escuro}.svg`: monograma sobre o descritor.
- `ml-monograma-{claro,escuro}.svg`: monograma bicolor.
- `ml-monograma-mono-{tinta,papel}.svg`: monograma em uma cor, com o nó na mesma cor do traço, para carimbo, gravação e impressão a uma cor.
- `ml-icone-app.svg` e `ml-favicon.svg`: ícone com traço reforçado.

O sufixo `claro` indica o arquivo feito para fundo claro, e `escuro` o feito para fundo escuro. Os SVG têm fundo transparente.

## Construção

| Parâmetro | Valor |
|---|---|
| Linha central | `M0,200 L0,0 L100,110 L200,0 L200,200 L330,200` |
| Altura de caixa | 200 |
| Traço | 24 (12% da altura), junções arredondadas, terminais retos |
| Nó | centro (200,200), raio 22 |
| Área de proteção | o diâmetro do nó (44), na escala em uso, em todos os lados |
| Tamanho mínimo | 16 px, com o traço do favicon |

Abaixo de 48 px o traço engorda para manter a leitura: 26 no ícone de app, 30 em usos pequenos, 36 no favicon. Os valores estão em `PESOS`, no gerador.

## Cor

| Token | Hex | Uso |
|---|---|---|
| tinta | `#0E1A2B` | fundo escuro; traço e texto principal em fundo claro |
| papel | `#F5F3EF` | fundo claro; traço em fundo escuro |
| névoa | `#8FA2B8` | texto secundário em fundo escuro |
| ardósia | `#4A5868` | texto secundário e rótulos em fundo claro |
| hash | `#2DE1C2` | nó e destaques em fundo escuro |
| hash escuro | `#0A8C78` | nó em fundo claro |

Contraste medido (WCAG 2.x): tinta sobre papel 15,8:1; névoa sobre tinta 6,7:1; ardósia sobre papel 6,6:1; hash sobre tinta 10,5:1; hash escuro sobre papel 3,8:1. Por isso o hash escuro serve ao nó e a texto de 24 px ou mais em fundo claro, nunca a texto pequeno; a linha de atuação na assinatura clara sai em ardósia. O hash puro sobre papel fica em 1,5:1 e não deve ser usado.

## Tipografia

Space Grotesk nos pesos 300 e 500 para o descritor e títulos, com tracking de -0,02 em. JetBrains Mono no peso 400, em caixa alta e com tracking de 0,14 em, para rótulos, dados e a linha de atuação. As duas famílias estão sob SIL Open Font License 1.1 e não são distribuídas neste repositório; nos arquivos da marca o texto já está em contorno.

`0x4D4C` ("ML" em hexadecimal) é recurso de linguagem disponível para peças técnicas.

## Usos não permitidos

- Separar o M do L ou redesenhar a haste partilhada.
- Trocar a cor do nó por outra fora da paleta, ou usar o hash puro sobre fundo claro.
- Contornar, sombrear, aplicar gradiente ou distorcer a proporção.
- Recompor o descritor com outra fonte ou digitar o texto em vez de usar o arquivo.

## Regenerar os arquivos

```bash
pip install shapely fonttools uharfbuzz cairosvg pillow
python scripts/gerar_marca.py --fontes CAMINHO_DAS_FONTES
```

A pasta de fontes deve conter `SpaceGrotesk-Light.ttf`, `SpaceGrotesk-Medium.ttf` e `JetBrainsMono-Regular.ttf`, disponíveis nos repositórios oficiais `floriankarsten/space-grotesk` e `JetBrains/JetBrainsMono`.

## Pendências

- O nome "Convergência Digital" coincide com o de um portal brasileiro de notícias de TI e telecom. A decisão de manter, ajustar ou substituir o nome precede o pedido de registro no INPI.
- O canvas de trabalho com as pranchas da marca está em <https://claude.ai/artifact/GWyQTxyxssSHsTeo51uy2g>.

## Direitos

Marca e arquivos de identidade visual de uso exclusivo da ML Convergência Digital. Todos os direitos reservados. O código em `scripts/` pode ser reutilizado internamente.
