# Anatomia Viva 3D

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Licença MIT](https://img.shields.io/badge/código-MIT-2ea44f)](LICENSE)
[![Atlas](https://img.shields.io/badge/atlas-masculino%20%2B%20feminino-b3272d)](#cobertura-anatômica)
[![Windows](https://img.shields.io/badge/Windows-instalador-0078D4?logo=windows)](https://github.com/luizpaulo-antunes/anatomia-viva-3d/releases/latest/download/AnatomiaViva3D-Windows.zip)

Atlas anatômico 3D local e interativo para estudo. Permite explorar estruturas, pesquisar em português ou latim, selecionar diretamente no corpo, isolar sistemas e consultar informações e proveniência sem depender de uma conexão durante o uso.

> [!IMPORTANT]
> Este é um recurso educacional. Não deve ser usado para diagnóstico, planejamento clínico ou como única fonte de informação médica.

## Download para macOS

A versão **0.6.2** inclui o aplicativo e os dados para uso offline em MacBooks com **macOS 15 ou posterior**. No menu Apple → **Sobre Este Mac**, confira o chip ou processador.

| MacBook | Imagem de disco |
| --- | --- |
| Chip Apple (série M) | [Baixar para Apple Silicon (arm64)](https://github.com/luizpaulo-antunes/anatomia-viva-3d/releases/download/v0.6.2/AnatomiaViva3D-macOS-arm64-0.6.2.dmg) |
| Processador Intel | [Baixar para Intel (x86_64)](https://github.com/luizpaulo-antunes/anatomia-viva-3d/releases/download/v0.6.2/AnatomiaViva3D-macOS-x86_64-0.6.2.dmg) |

Abra o DMG, arraste **Anatomia Viva 3D** para **Aplicativos** e abra a cópia instalada. Os pacotes têm assinatura local ad hoc.

## Download para Windows

[**Baixar o instalador do Anatomia Viva 3D (.zip)**](https://github.com/luizpaulo-antunes/anatomia-viva-3d/releases/latest/download/AnatomiaViva3D-Windows.zip)

Extraia o ZIP e execute `AnatomiaViva3D-Setup-<versão>.exe`. Python e a biblioteca anatômica já acompanham o instalador.

## Estudar anatomia em casa

Selecione **Feminino** e abra **Estudar um sistema em 3D** para escolher ossos, nervos dos membros, encéfalo e medula, músculos, órgãos, vasos ou articulações. Gire o modelo e clique numa estrutura para ver nome, localização e função. O atalho de nervos dos braços e pernas mostra os trajetos junto ao esqueleto. Para estudar um osso específico, abra **Ossos de corpo inteiro** ou use a busca.

[Esqueleto feminino com os nervos dos membros em 3D](docs/imagens/esqueleto-feminino-nervos.jpg).

Em **Músculos do ombro**, veja supraespinal, infraespinal, subescapular e deltoide dos dois lados, com escápulas e úmeros da mesma paciente. O complemento MuscleMap adiciona 32 superfícies musculares dessa aquisição. O redondo menor não tem uma malha própria nesta referência. [MuscleMap](https://github.com/MuscleMap/MuscleMap).

[Ver os músculos do ombro](docs/imagens/musculos-femininos-ombro.jpg) · [Ver o plexo braquial](docs/imagens/plexo-braquial-feminino.jpg).

## O que há no aplicativo

- rotação, zoom, deslocamento e vistas anatômicas predefinidas;
- modelos masculino e feminino independentes, com busca, seleção e referências próprias;
- seletor **Modelo anatômico: Masculino ou Feminino**; nunca há sobreposição ou reaproveitamento de estruturas entre os corpos;
- ossos, articulações/ligamentos/fáscias, músculos, cardiovascular, linfático, nervoso e vísceras;
- seleção pelo modelo ou pela árvore, com enquadramento anatômico regional estável;
- estrutura selecionada sólida e contornada, com somente os ossos próximos como referência anatômica discreta;
- pesquisa por nome em português, termo latino, sistema e região;
- isolamento, ocultação, opacidade e filtros por sistema;
- nomes em português associados à Terminologia Anatomica 2 quando disponíveis;
- descrições, funções, classificações, regiões e lateralidade sempre exibidas em português;
- fonte e licença da referência, com identificador TA2 ou rótulo de origem quando disponível;
- relatório de cobertura e verificação SHA-256 de todos os arquivos baixados;
- funcionamento offline depois da instalação;
- modelo BodyParts3D anterior preservado somente como fallback de compatibilidade.

## Cobertura anatômica

No painel esquerdo, escolha **Modelo anatômico** e depois **Referência 3D**. A busca consulta todas as referências do corpo escolhido. Clique duas vezes em um item de **Resultados em outras referências** ou pressione Enter para abrir o modelo e selecionar a peça. Os filtros atuam na cena aberta. Cada referência mantém a pose e as proporções de sua fonte.

| Corpo | Referência disponível offline | Itens selecionáveis |
| --- | --- | ---: |
| Masculino | Anatomia interna · Z-Anatomy, em sete sistemas | 2.827 |
| Masculino | Superfície · HRA Visible Human Male | 1 |
| Feminino | Corpo e órgãos · HRA (v1.5 com complemento v1.10) | 949 |
| Feminino | Músculos, órgãos, vasos e ossos · s1380 | 145 |
| Feminino | Antebraço, punho e mão direitos · Vrije Universiteit Amsterdam | 68 |
| Feminino | Esqueleto e nervos dos membros · BoneHub | 221 |
| Feminino | Musculatura da pelve e dos membros inferiores · University of Denver | 76 |
| Feminino | Nervos periféricos · REVA (trajetos digitalizados) | 44 |

As seis referências femininas somam **1.503 itens selecionáveis**. Os 949 do HRA correspondem ao modelo principal. Uma mesma estrutura pode aparecer em diferentes aquisições, e um item pode representar um órgão, um grupo de ossos, um trajeto nervoso ou os marcos de uma articulação. A contagem masculina de 2.827 refere-se à anatomia interna do Z-Anatomy.

Na referência **Músculos, órgãos, vasos e ossos · s1380**, você pode selecionar 145 superfícies da mesma aquisição feminina, entre elas as costelas, as vértebras, os lobos pulmonares, o coração, as veias cavas, os rins, os glúteos e a medula espinal. Os fêmures terminam nas coxas proximais. Na referência **Antebraço e mão direita**, os 68 itens são 46 grupos de pontos musculares, cinco expansões extensoras e 17 articulações com 24 eixos de rotação medidos em dissecção. As esferas indicam os pontos medidos e as linhas representam as ligações entre eles. [TotalSegmentator](https://doi.org/10.5281/zenodo.10047292) · [Dados da mão e do antebraço](https://doi.org/10.6084/m9.figshare.4434791.v1).

Em **Estudo → Tomografia feminina**, escolha a aquisição, o plano axial, coronal ou sagital e a janela para osso, pulmão ou tecidos moles. A opção **Volume 3D** permite girar a tomografia. Os três volumes vêm de duas aquisições femininas.

| Aquisição | Região | Resolução do volume distribuído |
| --- | --- | --- |
| Visible Human Female (NLM) | Corpo inteiro | 434 cortes axiais espaçados de 4 mm |
| Visible Human Female (NLM), mesma doadora | Cabeça e face | 225 cortes axiais consecutivos, voxels de 1 × 1 × 1 mm |
| TotalSegmentator s1380 | Da cabeça às coxas proximais | 271 cortes axiais de 3 mm, no espaço das 145 superfícies segmentadas |

Para examinar o relevo facial ou os ossos do nariz e das órbitas, abra o volume de **cabeça e face** e alterne entre as janelas de tecidos moles e osso. As imagens permitem estudar tecidos em continuidade, inclusive nas regiões que ainda aguardam segmentação individual. Crédito dos dados Visible Human Female: *Courtesy of the U.S. National Library of Medicine*. [Visible Human Project](https://www.nlm.nih.gov/research/visible/visible_human.html).

O esqueleto feminino inclui crânio, mandíbula, costelas, mãos e pés. Cada malha pode reunir mais de um osso. A aquisição original é parcial no cotovelo direito; as três peças afetadas estão identificadas. No corpo feminino HRA, **Interior** expõe as estruturas sob a pele e **Superfície** restaura a vista externa. O complemento da revisão v1.10 acrescenta 48 malhas de discos intervertebrais e seus núcleos e 21 de anatomia oral. As oito peças gestacionais separadas do corpo no GLB original ficam fora da cena.

Para estudar os nervos, abra a referência interna do corpo desejado e use **Nervos**. O filtro nervoso masculino reúne 580 malhas. O feminino no HRA reúne 362, incluindo regiões do encéfalo, medula, olhos e nervos ópticos. Em **Nervo vago e ramos · REVA**, há 44 trajetos de uma dissecção feminina, incluindo os vagos cervicotorácicos e os nervos laríngeos recorrentes. Os tubos indicam o trajeto medido; a espessura desenhada é ilustrativa. Sobre o esqueleto feminino estão **78 trajetos didáticos**. Eles incluem raízes, troncos, divisões e fascículos do plexo braquial, nervos do ombro e ramos dos membros como safeno, fibular profundo e plantares. A geometria indica o percurso aproximado. [OpenStax](https://openstax.org/books/anatomy-and-physiology-2e/pages/13-4-the-peripheral-nervous-system) · [NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK526056/). A referência muscular feminina de Denver cobre a pelve e os membros inferiores.

**Dados → Consultar terminologia anatômica (TA2)** abre os 7.297 registros da tabela de nomenclatura distribuída com o aplicativo. A consulta aceita nome em português, latim, inglês ou identificador, inclusive para termos sem representação 3D.

Consulte [fontes e versões dos dados](docs/FONTES_E_COBERTURA.md) e [licenças de terceiros](THIRD_PARTY_LICENSES.md).

## Atualização dos dados

O instalador inclui as duas revisões estáveis. No aplicativo, use **Dados → Instalar/atualizar atlas moderno…**. O download dos dados tem aproximadamente **222 MB**, é salvo no perfil do usuário e cada arquivo é validado antes da ativação. Uma falha não substitui a biblioteca válida existente.

Pelo terminal:

```bash
anatomia-dados instalar
anatomia-dados verificar
anatomia-dados status
anatomia-dados relatorio
```

O relatório resume a biblioteca instalada e confirma a integridade dos arquivos.

## Executar pelo código-fonte

Requisitos: Python 3.10 ou superior e computador com suporte a OpenGL.

### macOS ou Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
anatomia-dados instalar
anatomia-3d
```

### Windows — PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
anatomia-dados instalar
anatomia-3d
```

O primeiro comando de dados baixa a revisão fixada para `data/zanatomy`. Os arquivos grandes ficam fora do histórico do Git.

## Controles

| Ação | Controle |
| --- | --- |
| Girar | arrastar com o botão esquerdo |
| Zoom | roda do mouse, teclas **+ / −** ou botões da barra superior |
| Deslocar câmera | arrastar com o botão direito |
| Selecionar | clicar no modelo ou na lista |
| Mostrar/ocultar | caixa ao lado da estrutura |
| Trocar o corpo completo | seletor **Modelo anatômico** no painel esquerdo |
| Reenquadrar seleção | tecla **F** ou botão **Reenquadrar** |
| Restaurar contexto | **Exibir todas as estruturas** |

Ao selecionar uma estrutura, a câmera enquadra uma região coerente — por exemplo, a cabeça ao selecionar um osso da face — e mantém um campo de visão mínimo para evitar aproximações exageradas em peças pequenas. A estrutura fica sólida, suavizada e com contorno claro. Para evitar o efeito confuso de muitas transparências sobrepostas, somente os ossos próximos permanecem como referência discreta; **Isolar** remove também esse contexto. Ao trocar entre Ossos, Músculos, Vasos, Nervos ou Órgãos, o aplicativo preserva a câmera e mostra o novo sistema somente no volume 3D atualmente visível. O botão **Exibir todas as estruturas** retorna ao corpo inteiro.

### Desempenho em computadores básicos

No Windows com até 12 GB de RAM, o aplicativo ativa automaticamente o **modo leve**. Cada sexo tem seu próprio cache 3D pré-otimizado, e somente um modelo permanece carregado na memória. No modelo feminino, o modo leve reserva cerca de 98 mil triângulos para a superfície do corpo, incluindo o rosto. O modo leve reduz triângulos e desliga a suavização de tela mais cara sem remover estruturas ou informações.

Para forçar um perfil ao executar pelo código-fonte, defina `ANATOMIA_3D_QUALIDADE=leve` ou `ANATOMIA_3D_QUALIDADE=detalhada`. O instalador para Windows já inclui o cache leve; para prepará-lo manualmente, execute `anatomia-dados otimizar`.

## Testes

```bash
python -m pip install -e '.[dev]'
python -m pytest
```

Os testes cobrem separação dos modelos masculino/feminino, referência HRA integral, conteúdo didático em português, perfil para PCs com pouca memória, redução geométrica, modelos legados, atualização segura, foco de câmera, parser GLB, primitivas GLTF sem compressão, descompressão Draco, transformações 3D e leitura da TA2.

## Organização

```text
src/anatomia_app/
├── atlas.py             # contrato de um atlas versionado
├── zanatomy.py          # download, hashes, TA2, GLB/Draco e cobertura
├── hra_female.py        # carregador do modelo feminino HRA independente
├── female_ct.py         # superfícies da tomografia feminina TotalSegmentator
├── female_hand.py       # pontos e eixos medidos no antebraço e mão direitos
├── ct_viewer.py         # cortes ortogonais e renderização de volume
├── references.py        # referências por corpo e índice de busca
├── main_window.py       # interface, seleção e renderização composta
├── catalog.py           # catálogo didático e fallback legado
├── bodyparts3d.py       # importador legado, não usado como padrão
└── geometry.py          # modo demonstrativo sem downloads

packaging/macos/         # aplicativo nativo e DMG para Apple Silicon e Intel
packaging/windows/       # PyInstaller, Inno Setup e build do ZIP
tools/                   # pacote de conteúdo e utilitários
tests/                   # testes automatizados
```

## Instalador do Windows

O pipeline gera:

```text
AnatomiaViva3D-Windows.zip
└── AnatomiaViva3D-Setup-<versão>.exe
```

O build baixa somente a revisão fixada, verifica hashes, executa os testes e inclui o atlas no instalador. Consulte [Instalador do Windows](docs/INSTALADOR_WINDOWS.md).

## Licenças e contribuição

O código é MIT. As malhas, a terminologia e as descrições mantêm suas próprias licenças; algumas estruturas têm restrição não comercial. Veja [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) antes de redistribuir dados.

Correções anatômicas são bem-vindas. Ao abrir uma issue, informe a estrutura, o sistema operacional, a revisão exibida em **Dados → Fonte, cobertura e licenças** e, se possível, uma captura de tela.
