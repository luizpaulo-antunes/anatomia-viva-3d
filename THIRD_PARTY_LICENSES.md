# Dados e licenças de terceiros

A licença MIT do código do Anatomia Viva 3D não relicencia dados anatômicos. Quem redistribuir um instalador ou pacote de conteúdo deve preservar os arquivos de licença e as atribuições abaixo.

## Z-Anatomy — atlas principal

- Projeto: https://github.com/Z-Anatomy/Models-of-human-anatomy
- Licença principal: Creative Commons Attribution-ShareAlike 4.0 International
- Revisão de terminologia: `767f14e0a4dfc55aa7c3455685b62339a4faec99`
- Exportação GLB reproduzível: https://github.com/nqwrc/3d-anatomy
- Revisão da exportação: `8ca3b7421bcfbe88b85859eb1983d5cf79f21749`

Atribuições solicitadas pela fonte:

- “BodyParts3D — The Database Center for Life Science — CC BY-SA 2.1 Japan”;
- “Z-Anatomy — The open source atlas of anatomy — CC BY-SA 4.0”.

Componentes incorporados pelo Z-Anatomy possuem termos adicionais:

- Brainder e White Matter — University of Washington;
- Cranial Nerves and Foramina — University of Dundee, CAHID — CC BY 4.0;
- Anatomy of the Inner Ear — University of Dundee School of Medicine — **CC BY-NC-SA 4.0**;
- Kidney — Lissie Cowley — **CC BY-NC 4.0**.

Consequentemente, o conjunto completo distribuído por este projeto deve ser tratado como não comercial. O aplicativo mostra a licença especial nas malhas de cóclea, vestíbulo e rim.

O texto original `License.txt` do exportador é incluído no pacote de dados e no instalador.

## Definições textuais

As definições fornecidas pelo Z-Anatomy vêm majoritariamente da Wikipédia, sob CC BY-SA 3.0 e GFDL. A URL do artigo é preservada quando consta no texto da fonte. A própria fonte alerta para possíveis erros de tradução automática. No aplicativo, esse material é identificado como descrição de referência em inglês, não como texto clínico revisado.

## Terminologia Anatomica 2

- Entidade: Federative International Programme for Anatomical Terminology (FIPAT), IFAA
- Fonte: https://ifaa.net/committees/anatomical-terminology-fipat/fipat-ifaa-terminologies/
- Edição: Terminologia Anatomica, segunda edição (TA2), publicada em 2019
- Licença declarada pela IFAA: Creative Commons Attribution-NoDerivatives 4.0

Os termos são lidos do CSV multilíngue distribuído pelo Z-Anatomy e não são alterados. A associação entre termo e malha é uma operação local do aplicativo e aparece no relatório de cobertura.

## BodyParts3D — fallback legado

### Versão 4.0

Atribuição: “BodyParts3D, © The Database Center for Life Science licensed under CC Attribution 4.0 International”.

- Fonte: https://dbarchive.biosciencedbc.jp/en/bodyparts3d/
- Download: https://dbarchive.biosciencedbc.jp/en/bodyparts3d/download.html
- Licença: https://dbarchive.biosciencedbc.jp/en/bodyparts3d/lic.html
- DOI do conjunto IS-A 99%: `10.18908/lsdba.nbdc00837-007`

### Espelho da versão 3.0

- Fonte: https://github.com/Kevin-Mattheus-Moerman/BodyParts3D
- Licença: Creative Commons Attribution-ShareAlike 2.1 Japan
- Atribuição: “BodyParts3D, © The Database Center for Life Science licensed under CC Attribution-ShareAlike 2.1 Japan; STL mirror by Kevin Mattheus Moerman”.

## NIH/HuBMAP Human Reference Atlas

O aplicativo inclui como modelo feminino independente o objeto de referência integral `united-female` v1.5. O GLB de aproximadamente 202 MiB é redistribuído sem mesclar suas malhas com o Z-Anatomy e é carregado em seu espaço de coordenadas original.

- Portal: https://humanatlas.io/3d-reference-library
- Objeto usado: https://cdn.humanatlas.io/digital-objects/ref-organ/united-female/v1.5/assets/3d-vh-f-united.glb
- SHA-256 do GLB original: `472567a56896b9b7890508da6501fbf858e56aaa30745365f7a71ade782b529c`
- Revisão: `united-female` v1.5, Visible Human Female
- Repositório de releases históricas: https://github.com/hubmapconsortium/ccf-releases
- Licença dos objetos de referência: CC BY 4.0, conforme os metadados do HRA

As 880 estruturas exibidas da revisão v1.5 informam a fonte, a revisão, o perfil anatômico, a licença e o identificador FMA/UBERON disponível. As regiões encefálicas identificadas por `Allen_` derivam do Allen Human Brain Atlas, espelhado e redimensionado pelo HRA para a referência feminina. [Proveniência do encéfalo](https://github.com/hubmapconsortium/hra-kg/blob/main/digital-objects/ref-organ/brain-female/v1.4/raw/metadata.yaml).

### Boca e discos intervertebrais femininos do HRA v1.10

O suplemento reúne 69 malhas no espaço de coordenadas do objeto `united-female` v1.10. A distribuição preserva a pose publicada, converte os eixos, simplifica superfícies densas e apresenta nomes em português. As malhas derivadas são distribuídas sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). O extrator `tools/build_hra_female_supplement.py` verifica o SHA-256 do [GLB original](https://cdn.humanatlas.io/digital-objects/ref-organ/united-female/v1.10/assets/3d-vh-f-united.glb), `95f0c3d2f918582608692ca1139e8bdb18c147a16470e9ee9af8b276bd77c422`.

- **Boca, 21 malhas.** Heidi Schlehlein, *3D Reference Organ for Mouth, Female*, v1.0, NIH/HuBMAP. Geometria baseada no Visible Human Female da U.S. National Library of Medicine. [Objeto e DOI](https://doi.org/10.48539/HBM856.VZWZ.422).
- **Discos intervertebrais e núcleos pulposos, 48 malhas.** Heidi Schlehlein, *3D Reference Organ for Intervertebral Discs, Female*, v1.0, NIH/HuBMAP. Kristen Browne modelou os discos e Heidi Schlehlein os ajustou à coluna de referência. Dados de origem do Visible Human Dataset da U.S. National Library of Medicine. [Objeto e DOI](https://doi.org/10.48539/HBM824.BNBP.227).

## Superfície masculina independente — Human Reference Atlas

Kristen Browne e Heidi Schlehlein, *3D Reference Organ for Skin, Male*, revisão `skin-male v1.4`, NIH/HuBMAP, derivada do Visible Human Male da National Library of Medicine. [Objeto de referência e DOI](https://doi.org/10.48539/HBM953.DCMN.563) · [Metadados no GitHub](https://github.com/hubmapconsortium/hra-kg/blob/main/digital-objects/ref-organ/skin-male/v1.4/raw/metadata.yaml) · [Licença CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

A vista externa mantém a pose desta referência. O aplicativo distribui uma cópia comprimida em Draco e outra com menos triângulos para o modo leve. O script `tools/build_male_surface.py` reproduz as duas cópias a partir do [GLB original](https://cdn.humanatlas.io/digital-objects/ref-organ/skin-male/v1.4/assets/3d-vh-m-skin.glb).

## Esqueleto feminino BoneHub

S. H. Alavi e M. Asseln (2026), *Visible Human Full-Skeleton 3D Bone Models*, University of Twente. Inclui as 143 malhas do diretório `webpage/Mesh/02_Female` do visualizador público. Neste aplicativo as coordenadas são convertidas de milímetros para metros. Os nomes são traduzidos e a malha pode ser simplificada no modo leve. A pose original é preservada nesta vista independente. [Dados e DOI](https://doi.org/10.57967/hf/10464) · [Revisão das malhas](https://github.com/BoneHub/Educational-Atlas/tree/c315569199186c94e72e4bc509cd0110eb3b78e6/webpage/Mesh/02_Female) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Músculos femininos da pelve e dos membros inferiores

T. E. Andreassen, D. R. Hume, L. D. Hamilton, K. E. Walker, S. E. Higinbotham e K. B. Shelburne (2023), *Three Dimensional Lower Extremity Musculoskeletal Geometry of the Visible Human Female and Male*, University of Denver, Scientific Data 10, 34. Os dados de imagem subjacentes são do Visible Human Project, U.S. National Library of Medicine. [Publicação](https://doi.org/10.1038/s41597-022-01905-2) · [Dados femininos](https://digitalcommons.du.edu/visiblehuman/1/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

O pacote de 76 músculos utiliza a adaptação do Human-Atlas que simplificou as superfícies e ajustou grupos musculares por rotação, escala uniforme e translação. O nosso conversor seleciona exclusivamente a coleção `donor-muscle`, orienta os eixos para o visualizador e elimina triângulos de área zero. Os músculos são exibidos em sua própria cena. As malhas de outras doadoras e os complementos masculinos presentes em outros grupos do repositório original ficam fora do pacote. [Atribuição e modificações da versão usada](https://github.com/slorksmo/Human-Atlas/blob/831234cef6e6e75977f3cc9dc810ecd370e6a5c9/public/ATTRIBUTION.md).

Os dois pacotes locais podem ser reproduzidos com `tools/build_female_supplements.py`, a partir dos diretórios `webpage/Mesh/02_Female` (BoneHub) e `public/models` (Human-Atlas) nas revisões acima.

## Traçados femininos de nervos periféricos — SPARC REVA

Noa B. Nuzov, Shriya Minocha, Valerie H. Lam e colaboradores, *Reconstructing Human Vagal Anatomy (REVA) (CWRU & Duke) — 3D Nerve Tracing*, conjunto 543, versão 1 (2026). [Dataset, autores e DOI](https://doi.org/10.26275/40qf-1rhi) · [Publicação associada](https://doi.org/10.21203/rs.3.rs-7707775/v1) · [Protocolo de dissecção](https://doi.org/10.17504/protocols.io.yxmvmb976g3p/v1) · [Protocolo de traçado](https://doi.org/10.17504/protocols.io.dm6gpm98pgzp/v1) · [Licença CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Foram selecionados 44 arquivos da série `SmoothedCoordinatesData/InSitu` de uma única dissecção feminina. Os pontos das curvas suavizadas pela equipe original são armazenados em precisão simples. A renderização converte milímetros em metros e acrescenta um tubo de raio uniforme para tornar cada trajeto visível. A espessura apresentada é gráfica. O script `tools/build_female_vagus.py` verifica o manifesto e o hash de cada CSV utilizado para reproduzir o arquivo distribuído.

## Mão, punho e antebraço direitos — dissecção feminina VU/TU Delft

Mojtaba Mirakhorlo, Judith M. A. Visser, B. A. A. X. Goislard de Monsabert, F. C. T. van der Helm, H. Maas e H. E. J. Veeger, *Anatomical parameters for musculoskeletal modeling of the hand and wrist*. [Conjunto de dados e suplemento original](https://doi.org/10.6084/m9.figshare.4434791.v1) · [Artigo](https://doi.org/10.1080/23335432.2016.1191373) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

O conversor `tools/build_female_hand.py` extrai as tabelas 3 e 7 de `Suppl2.docx` (Figshare 7162265). A vista independente representa os pontos medidos de 46 grupos musculares e cinco expansões extensoras. Para 17 articulações, representa 24 eixos a partir de posição e direção publicadas. A escala foi convertida para metros, os eixos foram orientados para a vista anatômica e as legendas foram traduzidas. As esferas marcam amostras. As linhas são interpolações de espessura ilustrativa. O ponto de origem FPBd atribuído a MC3 em (9,1; 124,3; 118,6) mm fica fora da mão. Suas coordenadas constam no arquivo original extraído e foram omitidas da renderização.

## Tomografia e segmentações femininas do TotalSegmentator

Jakob Wasserthal e colaboradores, *TotalSegmentator*, conjunto v2.0.1. O caso público `s1380` é identificado como feminino na coluna `gender` dos metadados publicados. O aplicativo inclui 113 máscaras anatômicas não vazias como superfícies independentes, além dos cortes de TC da mesma aquisição. A região vai da cabeça às coxas proximais. A amostra e seus metadados estão espelhados pelo projeto PyVista. [Conjunto de dados](https://doi.org/10.5281/zenodo.10047292) · [Publicação](https://doi.org/10.1148/ryai.230024) · [Amostra e metadados na revisão usada](https://github.com/pyvista/data/tree/5a3de12d34c24aa5dd5e5db1cbc2defebc0d4da3/Data/whole_body_ct) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Para reproduzir os dados locais, instale `nibabel` no ambiente de construção do projeto e execute `python tools/build_female_ct.py s1380.zip` com o [arquivo original](https://raw.githubusercontent.com/pyvista/data/5a3de12d34c24aa5dd5e5db1cbc2defebc0d4da3/Data/whole_body_ct/s1380.zip). O conversor verifica o SHA-256 do arquivo. As máscaras de resolução isotrópica de 1,5 mm foram convertidas em superfícies suavizadas, simplificadas e comprimidas em Draco. Foram excluídos os rótulos de próstata, cistos renais e as máscaras vazias. Os dois fêmures são limitados pelo campo de aquisição. Os valores tomográficos em unidades Hounsfield foram reduzidos por média em blocos para voxels de 3 mm e armazenados em inteiros de 16 bits. Os eixos crescem para a esquerda, para posterior e para superior (LPS). As coordenadas das superfícies e dos centros dos voxels são expressas em metros.

## Tomografia de corpo inteiro do Visible Human Female

Courtesy of the U.S. National Library of Medicine. *The Visible Human Project*, série radiológica feminina `normalCT`. A NLM disponibiliza o conjunto em domínio público. O aplicativo usa as imagens axiais e a geometria dos cabeçalhos da série. Uma de cada quatro imagens originais foi reamostrada numa grade comum de 2,5 × 2,5 × 4 mm e convertida em unidades de atenuação para visualização. A reconstrução adicional da cabeça preserva 225 cortes consecutivos de 1 mm e uma grade isotrópica de 1 mm, no mesmo espaço físico. A versão distribuída contém apenas intensidades e geometria espacial. O script de reprodução é `tools/build_visible_female_ct.py`. [Projeto e atribuição](https://www.nlm.nih.gov/research/visible/visible_human.html) · [Condições de acesso e uso](https://www.nlm.nih.gov/research/visible/getting_data.html) · [Série utilizada](https://data.lhncbc.nlm.nih.gov/public/Visible-Human/Female-Images/PNG_format/radiological/normalCT/index.html).

## Musculatura feminina do pescoço, ombro, dorso e pelve

MuscleMap Consortium, modelo de segmentação *contrast-agnostic whole-body* v1.4, licença MIT. Aplicado à aquisição feminina TotalSegmentator v2.0.1 s1380 (CC BY 4.0), preservando o referencial físico da aquisição. O exportador retém os 32 rótulos selecionados, remove interseções com as máscaras ósseas de referência e pequenos componentes desconectados, preenche cavidades internas e converte os contornos em malhas Draco. O aplicativo distribui as superfícies derivadas. [MuscleMap](https://github.com/MuscleMap/MuscleMap) · [Modelo original](https://doi.org/10.5281/zenodo.21929873) · [Exportação ONNX do Neurodesk](https://github.com/neurodesk/webapps/releases/tag/musclemap-model-v1.4-fp32) · [TotalSegmentator s1380](https://doi.org/10.5281/zenodo.10047292).
