# Estratégia de lançamento — brandpress

Documento interno, não faz parte da skill. Em português porque é pra nós.

---

## 1. O que temos de verdade a favor

Antes da tática, o que sustenta tudo: **a lacuna é real**. Procurei no registry
antes de construir. As skills de "brand identity" que existem são de três tipos:

- template de estratégia de marca (texto, framework, nada executável)
- geração de imagem de logo (raster, não editável, não serve pra gráfica)
- busca de logo de empresa que já existe

**Nenhuma produz arquivo de produção.** Essa é a frase inteira do
posicionamento, e ela é verificável — qualquer pessoa que duvidar vai procurar e
confirmar. Posicionamento que aguenta verificação é o que sustenta estrela a
longo prazo.

O segundo ativo é mais raro: **os erros documentados**. As armadilhas do
`anti-patterns.md` (o hexágono vazado que virou símbolo de radiação, a gota que
virou chama, a forma rachada que lê como falha) não estão em manual nenhum — são
cicatriz de projeto real. É o tipo de conteúdo que as pessoas salvam e
compartilham mesmo sem instalar nada.

## 2. O gancho

Não anuncie a ferramenta. Conte o erro.

> Pedi um logo pro Claude pra uma empresa de pagamentos. Ele entregou um
> hexágono vazado com três hexágonos menores em simetria radial de 120°.
>
> Isso é o símbolo de radiação.
>
> Não é burrice do modelo — é a forma mais natural de desenhar "um valor
> dividido em partes". Qualquer designer humano tropeça nisso também. A
> diferença é que o designer humano *olha* o resultado.
>
> Então escrevi uma skill que olha.

Esse é o post. A ferramenta entra no final como consequência, não como pitch.
Gancho de erro concreto performa muito melhor que "lancei uma ferramenta", e
esse erro é visual — dá pra mostrar a imagem lado a lado com o símbolo de
radiação real.

**Faça essa imagem comparativa antes de postar.** É o único ativo que falta.

## 3. Sequência de lançamento

Não dispare tudo no mesmo dia. Cada canal alimenta o próximo com prova social.

**Dia 0 — casa arrumada**
- Repo público, topics preenchidos, description no lugar
- Release `v1.0.0` com tag (aparece no feed de quem segue você)
- 4 ou 5 issues abertas marcadas `good first issue` — repo sem issue parece
  morto, e quem chega querendo contribuir precisa de porta de entrada
- Testar o `npx skills add` de verdade, numa máquina limpa. Se o comando do
  README falhar, todo o resto é desperdício

**Dia 1 — registries**
- Submeter em [skills.sh](https://skills.sh)
- PR nas listas `awesome-claude-code` e `awesome-agent-skills`
- Esses não trazem pico, trazem fluxo constante e são o que sustenta o repo
  depois que o pico passa

**Dia 2 — X/Twitter e LinkedIn**
- Thread com o gancho da seção 2
- Imagem 1: o símbolo de radiação vs. o que foi pedido
- Imagem 2: `showcase.png`
- Imagem 3: a saída do terminal com os `[PASS]`
- Fechar com o link. Um link só, no último post

**Dia 3–4 — Reddit**, um por dia, nunca o mesmo texto:
- `r/ClaudeAI` — foco em agent skill
- `r/LocalLLaMA` — foco em "funciona com qualquer agente, é markdown + python"
- `r/graphic_design` — **cuidado**: essa comunidade é hostil a IA em design. Só
  poste se o enquadramento for honesto: "ferramenta que produz arquivo de
  produção de verdade, e que documenta os erros que a IA comete em design". Não
  poste como "IA substitui designer". Não vai ser bem recebido e você não
  acredita nisso mesmo.

**Dia 5 — Show HN**
- Título: `Show HN: Brandpress – an agent skill that outputs press-ready brand files`
- Primeiro comentário seu explicando o gancho e as limitações conhecidas
- HN premia limitação declarada e detesta marketing. A seção "Known
  limitations" do CHANGELOG é sua amiga aqui
- Terça a quinta, 9h–11h no horário do leste dos EUA

**Semana 2+ — cadência**
- Um post por semana com UMA armadilha do `anti-patterns.md` como conteúdo
  isolado, sem pedir nada. Isso constrói autoridade e traz gente pro repo por
  utilidade, não por anúncio

## 4. O que faz diferença de verdade

Em ordem de impacto:

1. **O `npx skills add` funcionar de primeira.** Instalação quebrada mata mais
   repo do que README ruim.
2. **Um GIF de 20 segundos** do comando rodando e o PDF abrindo. É o ativo de
   maior conversão num README e ainda não temos. Grave com qualquer captura de
   tela e coloque logo abaixo do hero.
3. **Responder issue em menos de 24h nas primeiras duas semanas.** Repo que
   responde rápido vira repo que as pessoas contribuem.
4. **A imagem comparativa do radiação.** É o que faz alguém parar de rolar.

## 5. O que não fazer

- Não comprar estrela, não pedir estrela em troca de nada, não usar rede de
  contas. Além de desonesto, o GitHub detecta e pune.
- Não postar nos 6 canais no mesmo dia. Parece spam e queima o gancho.
- Não prometer o que a skill não faz. Ela não faz busca de anterioridade de
  marca, não garante originalidade e não substitui designer sênior em projeto
  de marca grande. Dizer isso em voz alta aumenta credibilidade em vez de
  diminuir.
- Não brigar em `r/graphic_design`. Se a recepção for hostil, agradeça e saia.

## 6. Métrica honesta

Estrela é vaidade. O que indica que a skill é boa:

- alguém abriu uma issue com um anti-pattern que a gente não conhecia
- alguém mandou PR com um `build_example.py` de outra marca
- alguém usou em cliente real e voltou pra contar

Se em 30 dias tiver 3 contribuidores externos e 0 issue aberta sem resposta, a
skill está viva — independente do número de estrelas.

## 7. Pendências antes de anunciar

- [ ] Testar `npx skills add DiegoAmorimDev/brandpress` em máquina limpa
- [ ] Gravar o GIF de 20s e colocar no README
- [ ] Montar a imagem comparativa (marca rejeitada × símbolo de radiação)
- [ ] Abrir 4–5 `good first issue`
- [ ] Criar a release `v1.0.0` com tag
- [ ] Preencher topics e description no GitHub
