# Fontes, atualidade e limites

## O que “atual” significa neste projeto

O Anatomia Viva 3D separa três coisas que frequentemente são confundidas:

1. **geometria** — a forma 3D e sua segmentação;
2. **terminologia** — o nome oficial e sua hierarquia;
3. **conteúdo didático** — descrição, função e relações.

Uma revisão recente do arquivo não prova que toda geometria foi produzida recentemente. Por isso o aplicativo registra tanto a revisão utilizada quanto a proveniência histórica da malha.

## Fontes adotadas

### Z-Anatomy

É o atlas local principal por reunir sete sistemas no mesmo espaço de coordenadas, estruturas bilaterais e nomes multilíngues. A exportação usada foi produzida em 21/09/2026 e está fixada pelo commit `8ca3b7421bcfbe88b85859eb1983d5cf79f21749`. A terminologia vem do commit `767f14e0a4dfc55aa7c3455685b62339a4faec99`, de 18/10/2026.

O próprio projeto Z-Anatomy declara que parte das malhas deriva do BodyParts3D, que as definições dependem fortemente da Wikipédia e que ainda há estruturas ausentes e validação final pendente. O Anatomia Viva 3D mantém essas ressalvas visíveis.

As definições textuais em inglês da fonte não são apresentadas ao estudante. A interface gera para cada item uma síntese em português baseada no sistema, na classe anatômica, na região, na lateralidade e, quando identificável pelo nome, na ação ou função específica. O texto informa sua natureza didática e não inventa origem, inserção ou inervação quando esses dados não estão disponíveis na fonte.

### Terminologia Anatomica 2 (TA2)

A TA2 é o padrão internacional da IFAA/FIPAT para anatomia humana adulta. Foi publicada em 2019 e é mantida continuamente. O CSV multilíngue é usado sem alterar os termos; o pareamento com nomes das malhas é auditado.

### NIH/HuBMAP Human Reference Atlas

O objeto integral `united-female` v1.5 constitui um segundo atlas, independente do masculino. O aplicativo exibe 880 das 888 malhas da v1.5 e mais 69 de anatomia oral e discos intervertebrais da v1.10, totalizando 949 na cena HRA. As oito peças da referência gestacional separada estão fora da posição anatômica neste corpo e são omitidas. As demais permanecem no espaço de coordenadas do Visible Human Female e abrangem os sistemas tegumentar, nervoso, muscular, reprodutor, digestório, urinário, circulatório, respiratório, linfático e esquelético. O SHA-256 do GLB é fixado e fonte, revisão, sexo, licença CC BY 4.0 e identificador ontológico aparecem em cada item.

Ao alternar o seletor, o aplicativo remove da cena todas as malhas, pesquisas e índices do sexo anterior antes de carregar o novo atlas. Não há registro espacial, sobreposição ou compartilhamento de estruturas entre os modelos. A cobertura do HRA é desigual — detalhada em encéfalo, vísceras e vasos, mas menor em músculos e ossos individualizados — e essa lacuna é mantida visível em vez de ser preenchida com anatomia masculina.

### BodyParts3D

Permanece disponível apenas como fallback legado. Não é mais o atlas padrão. Ele é útil para compatibilidade e comparação histórica, mas a própria documentação da fonte informa que nem todo conceito anatômico tem uma malha correspondente.

## Auditoria reproduzível

Execute:

```bash
anatomia-dados verificar
anatomia-dados relatorio
```

`verificar` recalcula o SHA-256 dos sete GLBs masculinos, do GLB feminino e dos arquivos terminológicos. `relatorio` audita a cobertura Z-Anatomy e informa:

- contagem por sistema;
- percentual de associação exata à TA2;
- disponibilidade de descrições;
- nomes não associados;
- rótulos questionáveis da fonte;
- limitações conhecidas.

## Limites desta revisão

- os modelos masculino e feminino vêm de fontes e segmentações diferentes e não devem ser comparados como se tivessem a mesma granularidade;
- não representa variações anatômicas populacionais e individuais;
- “estrutura selecionável” não equivale a “órgão” ou “músculo único”;
- descrições da fonte estão majoritariamente em inglês, são usadas apenas na auditoria de cobertura e não constituem revisão clínica;
- parte da geometria possui origem histórica anterior à revisão do repositório;
- nenhum dos modelos representa variações anatômicas individuais nem equivale a registro clínico.

O objetivo não é afirmar uma perfeição inexistente. É oferecer o atlas aberto mais amplo e recente compatível com o aplicativo, tornar cada decisão auditável e permitir substituir ou complementar fontes sem reescrever a interface.

## Referências para a separação dos modelos

O [Human Atlas](https://github.com/ashemag/human-atlas) exemplifica a organização de camadas e distingue conceitos nomeados de malhas selecionáveis. O [BoneHub Educational Atlas](https://github.com/BoneHub/Educational-Atlas) mantém inventários masculino e feminino de ossos segmentados. O Anatomia Viva carrega cada referência em uma cena própria e mostra no painel de detalhes a origem da geometria.

A pele masculina provém do [HRA skin-male](https://doi.org/10.48539/HBM953.DCMN.563). A vista óssea feminina usa o conjunto feminino do BoneHub. A vista muscular usa somente as malhas femininas de pelve e membros inferiores derivadas de [Andreassen et al.](https://doi.org/10.1038/s41597-022-01905-2). O BoneHub agrupa alguns ossos numa única malha, como as falanges de um dedo.

### Cobertura do sistema nervoso

A referência masculina Z-Anatomy inclui 580 malhas classificadas no sistema nervoso. A feminina HRA inclui 362: há estruturas do encéfalo, medula, olhos e nervos ópticos. A contagem inclui regiões e componentes dos órgãos dos sentidos. Na referência independente [REVA / SPARC 543](https://doi.org/10.26275/40qf-1rhi), 44 trajetos cervicais, torácicos e de ramos associados foram digitalizados em uma dissecção feminina. A espessura dos tubos é uma escolha gráfica. Na cena **Esqueleto e nervos dos membros**, os 78 trajetos didáticos seguem pontos de referência desenhados no esqueleto feminino do BoneHub, com bibliografia por estrutura. A posição e a espessura são aproximadas. As ramificações periféricas finas ainda têm cobertura incompleta. Segundo os [metadados do encéfalo feminino HRA](https://github.com/hubmapconsortium/hra-kg/blob/main/digital-objects/ref-organ/brain-female/v1.4/raw/metadata.yaml), a própria fonte ajustou regiões do Allen Brain Atlas ao corpo de referência.

Na série feminina do BoneHub, a tomografia apresenta truncamento no cotovelo direito. Úmero, rádio e ulna direitos têm cobertura parcial nessa região. O aplicativo indica essa limitação nas estruturas afetadas. [Limitações da aquisição BoneHub](https://huggingface.co/datasets/BoneHub/visible-human-3d-models#known-limitations).

### Tomografias femininas

Em **Estudo → Tomografia feminina**, a série da NLM permite percorrer a cabeça, tronco, membros superiores e inferiores até os pés. São 434 cortes axiais distribuídos em 1,73 m, com reconstruções coronal, sagital e volumétrica. O volume **Cabeça e face a 1 mm** usa 225 cortes consecutivos da mesma aquisição e possibilita estudar o contorno facial e o crânio em maior detalhe. Cada janela realça diferentes faixas de atenuação. Os cortes representam o material dentro do campo adquirido e têm resolução reduzida para uso offline. [Visible Human Project](https://www.nlm.nih.gov/research/visible/visible_human.html).

A segunda aquisição, **Músculos, órgãos, vasos e ossos · s1380**, tem 145 superfícies identificadas em seis sistemas, incluindo as 32 segmentações musculares adicionais. Cada superfície está registrada nos cortes da própria paciente. Selecione uma peça nessa cena e abra a tomografia para ver o corte que passa pelo centro da sua malha. A região dos fêmures termina na coxa proximal. [TotalSegmentator v2.0.1](https://doi.org/10.5281/zenodo.10047292).

### Mão e antebraço direitos

A dissecção feminina de Mirakhorlo e colaboradores fornece 46 porções musculotendíneas, cinco conjuntos de pontos do aparelho extensor e 17 grupos de eixos articulares. Os traçados representam as medições no espaço original. Raios gráficos e marcadores facilitam a leitura dos pontos e eixos. [Dados e estudo da mão](https://doi.org/10.6084/m9.figshare.4434791.v1).


### Como as novas malhas musculares foram produzidas

O MuscleMap v1.4 segmenta músculos em cortes axiais. A inferência foi aplicada à aquisição feminina s1380 da biblioteca TotalSegmentator. O [ONNX publicado pelo Neurodesk](https://github.com/neurodesk/webapps/releases/tag/musclemap-model-v1.4-fp32) contém os 46 tensores convertidos para o motor `musclemap-mlx` 0.5.1. Usamos blocos de oito cortes, sobreposição de 50% e a opção `fast-fp16`. O script `tools/build_female_ct_muscles.py` prepara as 32 classes bilaterais selecionadas após revisão das máscaras e da relação com os ossos segmentados. Os contornos continuam sendo estimativas da segmentação automática.

O [Female Atlas](https://github.com/HiMahendraBeniwal/female-atlas/blob/main/public/ATTRIBUTION.md) e o [Human Autonomy](https://github.com/Nirmitee-tech/human-autonomy#data-sources-and-credits) exemplificam outra forma de ampliar cobertura, adaptando estruturas do BodyParts3D ao corpo feminino. Neste projeto o esqueleto, a musculatura segmentada e os modelos regionais femininos vêm de aquisições ou dissecções femininas. Os trajetos nervosos desenhados são identificados nas fichas.
