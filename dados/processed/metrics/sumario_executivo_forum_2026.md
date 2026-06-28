# 🏛️ SUMÁRIO EXECUTIVO: DIAGNÓSTICOE GOVERNANÇA DO ECOSSISTEMA BR-IA-HC

## 1. DESCOBERTAS CRÍTICAS (KEY FINDINGS)

O ecossistema brasileiro de Inteligência Artificial e Computação de Alto Desempenho (HPC) enfrenta uma crise estrutural de soberania tecnológica, caracterizada por uma profunda contradição entre a ambição de fomento público e a dependência crítica de infraestrutura estrangeira. A análise das evidências revela que, embora existam iniciativas de investimento massivo por parte de estatais como a Petrobras e editais governamentais, a execução técnica permanece refém de um monopólio de software e hardware (predominantemente NVIDIA), impedindo a portabilidade de código e a adoção de alternativas como AMD ou Intel.

Identificou-se um colapso na governança do Ministério da Ciência, Tecnologia e Inovação (MCTI), que, apesar de ser o órgão norteador, carece de pessoal técnico especializado para gerir tecnologias complexas (como *Wafer Level Packaging*) e sofre de uma fragmentação institucional severa, onde competências são dispersas entre diferentes pastas (Justiça, Fazenda). Paralelamente, observa-se uma desconexão entre a capacidade de investimento fiscal da Petrobras e a definição clara de como esses recursos serão aplicados na rede nacional de supercomputação (SINAPAD). O cenário atual aponta para um risco de "lock-in" tecnológico, onde o Brasil financia a infraestrutura, mas não controla a stack tecnológica, enquanto a reestruturação do SINAPAD avança sob a premissa de parcerias público-privadas, sem que os critérios de interoperabilidade e soberania estejam plenamente definidos.

## 2. MATRIZ DE ATRITOS E EVIDÊNCIAS REAIS

| Entidade | Vetor de Dor | Síntese da Evidência Real |
| :--- | :--- | :--- |
| **AMD** | **V1 - Dependência de Stack** | A plataforma de software livre não é portável; o código está preso ao hardware da NVIDIA, impedindo a execução em GPUs da AMD ou Intel. |
| **AMD** | **V2 - Papel na Infraestrutura** | A AMD atua como fornecedora da base de infraestrutura, mas enfrenta barreiras de adoção devido à dominância do ecossistema concorrente. |
| **AMD** | **V4 - Disparidade Geopolítica** | Empresas como Intel, AMD e IBM recebem editais do governo americano, enquanto o Brasil carece de suporte estatal equivalente para hardware alternativo. |
| **LNCC** | **V2 - Adequação de Infraestrutura** | A concessão de infraestrutura para o LNCC enfrenta desafios de adequação mínima nas unidades de pesquisa, mesmo com apoio de editais. |
| **LNCC** | **V4 - Fragmentação de Editais** | O LNCC venceu editais da FAPESP para atuação fora de São Paulo, evidenciando a necessidade de descentralização, mas com recursos dispersos. |
| **MCTI** | **V1 - Déficit de Especialização** | Há uma lacuna de três anos na discussão sobre tecnologias críticas como *Wafer Level Packaging*, sem avanço prático. |
| **MCTI** | **V2 - Ineficiência Operacional** | As próprias unidades de pesquisa do MCTI não conseguem manter uma adequação mínima de infraestrutura para HPC. |
| **MCTI** | **V3 - Vazio de Governança** | Não existe, atualmente, uma pessoa técnica no MCTI capaz de gerir e articular o desenvolvimento de tecnologias de IA. |
| **MCTI** | **V4 - Fragmentação Institucional** | O MCTI está fragmentado, com competências dispersas entre o MCTI da Justiça e o MCTI da Fazenda, dificultando a gestão unificada. |
| **NVIDIA** | **V1 - Monopólio de Software** | A plataforma de software livre é forçada a rodar na GPU da NVIDIA, consolidando a dominância de hardware e software da empresa. |
| **NVIDIA** | **V2 - Escalabilidade de Infraestrutura** | A NVIDIA expandiu seu papel de fornecedora de GPU para provedora de grande infraestrutura, aumentando a barreira de entrada para concorrentes. |
| **NVIDIA** | **V4 - Instabilidade Contratual** | A NVIDIA perdeu o contrato com o Plano Nacional de Inteligência (PNI), gerando incertezas sobre a continuidade do fornecimento. |
| **PETROBRAS** | **V1 - Escala de Investimento** | A máquina top da Petrobras possui 140 nós, com planos de investir em máquinas em todos os Cenapades, mas sem clareza de arquitetura. |
| **PETROBRAS** | **V2 - Foco Estratégico** | A Petrobras, como empresa de energia, é sede de supercomputadores, mas a definição de uso de todos os Cenapades ainda é incipiente. |
| **PETROBRAS** | **V3 - Capacidade Técnica** | Existe confiança na engenharia da Petrobras, mas a integração dessa capacidade técnica com a rede nacional de IA ainda é um desafio. |
| **PETROBRAS** | **V4 - Gestão de Recursos Fiscais** | Há dúvidas sobre quem capitalizou a Petrobras para o investimento fiscal e como os recursos da rede serão efetivamente utilizados. |
| **SINAPAD** | **V1 - Obsolescência de Hardware** | A máquina existente no SINAPAD é insuficiente ou obsoleta para as demandas atuais de IA e HPC. |
| **SINAPAD** | **V2 - Definição de Modelo** | O SINAPAD precisa ser redefinido como um laboratório de computação de alto desempenho, não apenas um conjunto de máquinas. |
| **SINAPAD** | **V4 - Modelo de Parceria** | A recriação do SINAPAD depende de parcerias público-privadas, com critérios de designação ainda em definição pela nova portaria. |

## 3. RECOMENDAÇÕES ESTRATÉGICAS PARA O SETOR

**1. Implementação de Mandato de Portabilidade de Código (Interoperabilidade)**
É imperativo que o MCTI, em conjunto com o LNCC, estabeleça uma política de "Hardware Agnostic" para todos os editais públicos. O financiamento de infraestrutura não pode estar atrelado a um único fornecedor (NVIDIA). Deve-se exigir que o software desenvolvido com recursos públicos seja compatível com stacks de hardware alternativos (AMD, Intel, IBM), rompendo o *lock-in* atual onde o código é forçado a rodar apenas em GPUs proprietárias.

**2. Criação de um Núcleo Técnico de Soberania no MCTI**
Para mitigar o vazio de governança (V3), o MCTI deve instituir imediatamente um comitê técnico especializado, com pessoal qualificado em *Wafer Level Packaging* e arquitetura de HPC. A fragmentação entre as pastas (Justiça, Fazenda) deve ser resolvida via um comitê interministerial de IA, centralizando a gestão de recursos e a definição de critérios para a nova portaria do SINAPAD, evitando a dispersão de competências.

**3. Estruturação de Parcerias Público-Privadas (PPP) com Cláusulas de Soberania**
A recriação do SINAPAD e os investimentos da Petrobras devem seguir um modelo de PPP que garanta a soberania nacional. Isso inclui cláusulas contratuais que exijam a transferência de conhecimento, a manutenção de *data centers* no Brasil e a garantia de que os recursos fiscais da Petrobras sejam aplicados em uma rede unificada de supercomputação, e não em silos isolados. A Petrobras deve atuar como âncora de demanda, mas com arquitetura aberta que permita a integração com a rede nacional de pesquisa.

**4. Descentralização e Modernização da Rede de Supercomputação**
Aproveitando a capacidade de investimento da Petrobras e os editais da FAPESP, deve-se acelerar a modernização dos Cenapades fora de São Paulo. A estratégia deve focar em criar uma malha de computação distribuída, onde o LNCC atue como coordenador técnico, garantindo que a infraestrutura fornecida (seja AMD, Intel ou NVIDIA) seja adequada às necessidades reais de pesquisa, superando a obsolescência das máquinas atuais do SINAPAD.