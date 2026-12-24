# Rainbomizer Android — requisitos e decisões de arquitetura

Este documento consolida os requisitos aprovados para a adaptação Android do Rainbomizer ao motor `sa_modern`. É uma especificação de desenvolvimento; não representa funcionalidades já implementadas nem uma build validada.

## Decisões confirmadas

- **Configuração:** todas as opções são lidas na inicialização. Alterações no INI só entram em vigor depois de reiniciar o jogo.
- **Comportamento de pedestres:** sorteio independente por pedestre, não um comportamento único por categoria ou grupo.
- **Veículos de missão:** qualquer modelo/categoria pode substituir o veículo original. A implementação deve preservar os objetivos e a lógica da missão, adaptando o veículo quando necessário.
- **Builds:** não gerar novas builds até que os requisitos sejam apresentados, a arquitetura seja revisada e os erros conhecidos sejam corrigidos.

## Princípios de fidelidade

1. Usar o Rainbomizer original como referência funcional e comportamental, não apenas como inspiração visual.
2. Portar os módulos e suas regras/exceções sempre que tecnicamente possível; não substituir sistemas complexos por versões simplificadas sem registrar a diferença.
3. Reutilizar os sistemas nativos do GTA SA/`sa_modern` para IA, física, tarefas, missões, áudio, clima e renderização.
4. Não alterar o papel lógico de uma entidade quando apenas sua aparência é randomizada.
5. Toda randomização deve ter limites válidos, fallback para o comportamento original e proteção contra referências/modelos não carregados.
6. Separar randomização visual de randomização funcional para permitir ativação independente no arquivo de configuração.

## Módulos previstos

### Tráfego e veículos

- Randomizar veículos do tráfego, incluindo veículos raros ou normalmente não usados pelo tráfego.
- Garantir que veículos criados pelo tráfego sejam entidades válidas, interativas e persistentes pelo ciclo de vida esperado; evitar veículos imóveis, sem colisão, sem motorista ou removidos indevidamente.
- Para aviões, helicópteros, barcos e veículos especiais, implementar uma política de tráfego apropriada ao ambiente e às limitações do motor.
- Ao entrar em contato com o jogador/ser assumido pelo jogador, transferir o veículo para o fluxo nativo de controle e física correspondente ao modelo escolhido. A transição não pode deixar tarefas, flags ou controladores do tráfego presos.
- Randomizar cores inclusive em veículos com pintura originalmente fixa (polícia, bombeiros, aeronaves, helicópteros etc.), respeitando materiais, liveries e paletas suportadas.
- Preservar handling, classe física, rodas, hélices, portas, armas, sirenes, água e demais componentes exigidos pelo modelo. Se um modelo não suportar um componente, usar fallback seguro sem corromper a entidade.

### Veículos e itens de missão

- Qualquer categoria de veículo pode ser escolhida, sem restrição por categoria equivalente.
- O veículo substituto deve cumprir a função exigida pelo script da missão: transporte terrestre, navegação, voo, perseguição, escolta, destruição, entrega, entrada/saída ou outro objetivo.
- Adaptar a missão por uma camada de compatibilidade que identifica a função exigida, instancia o modelo aleatório e conecta os controladores nativos apropriados.
- Manter referências de entidades, IDs, callbacks, condições de falha/sucesso e checkpoints consistentes.
- Randomização de itens de missão também deve preservar o contrato esperado pelo script (tipo de coleta, uso, quantidade, animação e condição de conclusão).
- Se uma adaptação não for segura para determinada combinação, não permitir corrupção do estado da missão: aplicar fallback controlado e registrar a exceção. Isso não muda a regra de seleção ampla; é uma proteção de estabilidade, não uma limitação arbitrária de categoria.

### NPCs e pedestres

- A aparência pode ser randomizada também para policiais, paramédicos, bombeiros, gangues e personagens de missão.
- A troca de modelo não pode substituir o tipo lógico do pedestre nem remover suas tarefas, armas, relações, estatísticas, respostas à lei, papel de emergência ou vínculos com scripts.
- O comportamento civil é sorteado individualmente por pedestre (pacífico, hostil, assustado, fugir, reagir, entre outros comportamentos que o motor suporte).
- O comportamento sorteado deve respeitar estados prioritários: cutscenes, scripts de missão, tarefas críticas, morte, entrada/saída de veículos e estados de emergência.
- Modelos devem estar carregados e ser compatíveis com skeleton/animações requeridos. Usar fallback para o modelo original quando não houver candidato seguro.

### Interface, áudio e efeitos

- Randomizar textos/linhas e áudio de acordo com o módulo correspondente do Rainbomizer original, preservando IDs, contexto, duração, legendas e sincronização.
- Randomizar ícones do mapa e elementos visuais da interface.
- Randomizar cores de textos, relógio, barras de vida/colete, ícones de inventário e demais paletas do HUD.
- Randomizar cores de fogo, veículos em chamas, explosões e efeitos relacionados sem alterar parâmetros físicos/danos/colisões.
- Randomizar céu, nuvens, coronas e outros elementos do timecycle com faixas válidas e coerentes por clima/horário. Neblina, distância de renderização, iluminação ambiente e água precisam de limites próprios; não usar valores irrestritos.

## Arquivo de configuração

Nome proposto: `rainbomizer.ini`, na pasta de configuração/dados do jogo que o port disponibilizar. A localização final deve ser confirmada no código de carregamento de arquivos do Android.

Exemplo de chaves propostas (nomes provisórios; manter compatibilidade depois de publicados):

```ini
[General]
RandomTraffic = true
RandomPeds = true
RandomPedBehavior = true

[Vehicles]
VehicleColors = true
MissionVehicles = true

[Missions]
MissionsRandom = true
MissionItems = true

[Interface]
TextsAndAudio = true
MapIcons = true
HUDColors = true
InventoryIcons = true

[Effects]
FireColors = true
ExplosionColors = true

[World]
TimecycleColors = true
```

Regras do parser:

- Ler uma vez durante a inicialização e manter uma configuração imutável durante a sessão.
- Se o arquivo não existir, gerar/usar defaults documentados.
- Chave ausente mantém seu default; valor inválido gera aviso e usa default.
- Comentários e espaços em branco são aceitos.
- Falha de leitura nunca pode impedir o jogo de iniciar.
- Não prometer hot reload: reiniciar o jogo é necessário para aplicar alterações.
- Cada módulo deve consultar sua própria opção; desativar um módulo não pode desativar os demais.

## Arquitetura de veículos: ciclo de vida

A randomização de modelo e o comportamento do veículo devem ser tratados como decisões separadas.

1. **Seleção:** escolher modelo aleatório elegível e verificar dados/model info.
2. **Criação:** criar entidade com classe física, componentes e recursos válidos.
3. **Tráfego:** atribuir controlador/tarefas de tráfego compatíveis com o ambiente e o tipo de veículo.
4. **Interação:** detectar a transição para veículo ocupado/assumido pelo jogador.
5. **Promoção:** encerrar o controlador de tráfego de forma limpa e deixar o veículo sob os sistemas nativos de controle/física.
6. **Destruição/remoção:** limpar referências, tarefas e recursos sem deixar ponteiros pendentes.

O comportamento de avião ou barco no tráfego não deve ser simulado apenas mudando o modelo. O motor precisa receber uma entidade válida e um controlador apropriado. O caminho de promoção para uso pelo jogador deve ser testado separadamente para cada família de veículos.

## Critérios de aceitação antes de uma nova build

- Auditoria estática dos quatro patches Android e verificação da instalação integral do overlay na revisão upstream fixada.
- Testes de parser INI: ausente, incompleto, inválido, opções true/false e comentários.
- Testes de seleção e fallback para modelos carregados/não carregados.
- Testes separados para tráfego terrestre, barcos, aeronaves e veículos especiais.
- Testes de transição tráfego → jogador → saída → retorno ao tráfego/abandono, sem congelamento ou desaparecimento inesperado.
- Testes de missões com veículos de categorias diferentes, incluindo sucesso, falha, checkpoints e reinício.
- Testes de NPCs especiais: aparência aleatória sem perda do papel lógico, tarefas, armas ou relações.
- Testes de cutscene e personagens de missão.
- Testes de estabilidade prolongados e análise de tombstones/logs Android.
- Somente depois desses critérios e da correção dos problemas conhecidos, preparar uma build de teste.

## Estado atual conhecido do repositório

Na revisão atual, o arquivo completo `overlays/sa_modern/src/Game/Peds/Ped.cpp` randomiza apenas pedestres civis do tipo masculino/feminino e exclui intervalos de modelos. Portanto, a randomização de aparência de policiais, emergência, gangues e personagens de missão **não está implementada**. A implementação atual de timecycle também usa uma paleta determinística por hora/clima e ainda precisa ser integrada ao futuro sistema de configuração. Os requisitos acima não devem ser confundidos com código já entregue.


## Referência de paridade com o Rainbomizer original

A configuração oficial do Rainbomizer organiza os recursos em randomizadores separados. A adaptação deve manter essa separação, ainda que os nomes do arquivo Android sejam simplificados. O inventário de referência inclui:

| Módulo original | Escopo que deve ser preservado na adaptação |
| --- | --- |
| Colour / TimeCycle | Cores de veículos, HUD, marcadores, textos, sprites, luzes, nuvens, estrelas, fogo, fades, céu, água e clima. |
| Traffic / Parked Car | Tráfego comum e especial, veículos estacionados, trens, barcos, aeronaves, motos, trailers e veículos de emergência. |
| Script Vehicle | Veículos de missões e atividades secundárias, incluindo regras de compatibilidade e exceções de scripts. |
| Mission | Randomização de missões, vínculos entre marcadores e missões, progressão, falhas e teletransportes. |
| Weapon / Pickups | Armas de jogador e NPCs, pickups de mundo/missão, colecionáveis, dinheiro e drops de pedestres. |
| Player / Ped / Cutscene | Modelo e roupa do jogador, aparência de pedestres comuns, policiais, gangues, personagens especiais e modelos de cutscene. |
| Sound / Language / GXT | Falas de missões e pedestres, efeitos sonoros, idiomas e textos de interface. |
| Map / Blip / Wanted / Riot / Police Heli | Ícones de radar, blips, sistema de procurado, eventos de tumulto e helicóptero policial funcional. |
| Handling / Weapon Stats / Particle / Object / Respawn / Animation | Randomizadores experimentais do original; devem ser avaliados individualmente e não ativados por padrão sem validação de estabilidade. |

O Rainbomizer original também possui opções próprias por randomizador (por exemplo, permitir aeronaves/barcos no tráfego, randomizar policiais e gangues, randomizar drops, escolher se a missão usa padrões genéricos ou ignora verificações). O arquivo Android deve expor controles equivalentes quando o módulo correspondente for portado. Não reduzir tudo a um único botão genérico se o original oferece controles separados.

### Estado de paridade nesta revisão

- O repositório mantém os quatro patches de plataforma Android em `patches/sa_modern/` e os arquivos-fonte completos da integração Rainbomizer em `overlays/sa_modern/`: tráfego, timecycle, cores de veículos, paleta do HUD, coronas e pedestres civis.
- O randomizador de pedestres atual ainda não cobre os grupos e personagens especiais configuráveis no original.
- A camada comum `rainbomizer_android_config.hpp` já lê o INI uma vez por inicialização. As opções ligadas a módulos implementados consultam essa configuração; as demais continuam reservadas e não têm efeito.
- Os módulos de veículos de missão, randomização de missão, pickups/drops, áudio/diálogo, idioma, cutscenes e blips ainda precisam de auditoria/portagem. Não considerar essas funções implementadas apenas porque existem no Rainbomizer upstream.
- A implementação Android deve estudar e adaptar os algoritmos do original, mas não copiar hooks de endereços fixos do executável Win32: o port deve usar APIs/sistemas reais de `sa_modern`.

## Progresso de implementação — fundação de configuração

- O arquivo `overlays/sa_modern/src/Game/Control/rainbomizer_android_config.hpp` contém a estrutura central `Config` com opções independentes para tráfego, pedestres, comportamento de pedestres, cores de veículos, veículos/itens/missões, textos/áudio, mapa, HUD, inventário, fogo, explosões e timecycle.
- O parser aceita seções INI, comentários `;`/`#`, espaços e valores booleanos `true/false`, `1/0`, `yes/no`, `on/off` (sem diferenciar maiúsculas/minúsculas).
- A configuração é carregada uma vez por processo. No Android, o caminho é resolvido a partir de `GTASA_USER_DIR` (que aponta para `<pasta do jogo>/Usuario`) e lido de `<pasta do jogo>/rainbomizer.ini`. Se não existir, permanecem os defaults.
- Os módulos já conectados consultam `GetTrafficConfig()` ou `GetConfig()`; as opções reservadas ainda precisam de implementação antes de serem consideradas funcionais.
- **A auditoria da integração direta passou.** A compilação ARM64 foi iniciada para validar os arquivos-fonte; ainda não há confirmação de funcionamento no aparelho.

## Integração de configuração — atualização

A fundação do INI foi conectada aos randomizadores já presentes nos arquivos-fonte do overlay:
- `RandomTraffic`: controla a substituição de modelos do tráfego e os filtros de classes em `[Traffic]`.
- `TimecycleColors`: controla a paleta de céu/nuvens.
- `VehicleColors`: controla a pintura aleatória; desativado, retorna ao seletor de cores original.
- `HUDColors`: controla a randomização da paleta compartilhada do HUD.
- `CoronaColors`: opção independente para cores de coronas/luzes.
- `RandomPeds`: controla a troca de aparência de pedestres civis atualmente coberta pelo overlay.

A configuração de NPCs especiais, comportamento aleatório de pedestres, fogo/explosões, ícones, áudio, missões e itens ainda é apenas declarada no INI e não está ligada a implementações correspondentes. Não anunciar essas opções como funcionais antes da portagem.

A integração foi migrada de seis patches Rainbomizer para nove arquivos-fonte completos. A auditoria atual aplica apenas os quatro patches de plataforma Android, instala os nove arquivos do overlay e verifica os pontos de integração. A compilação ARM64 está em validação separada.

## Próxima etapa — NPCs especiais (planejamento técnico)

- Adicionada a chave `[General] RandomSpecialPeds = false` ao parser central e ao exemplo INI. Ela é deliberadamente opt-in e **ainda não altera modelos**.
- A troca atual de modelos em `CPed::SetModelIndex` só cobre pedestres civis. Não ampliar esse hook diretamente para policiais, paramédicos, bombeiros, gangues ou personagens de missão: `m_nPedType` preserva parte da função, mas scripts e tarefas podem consultar o model ID, animações, armas e componentes específicos.
- Critérios para implementar NPCs especiais com segurança: separar identidade lógica/model ID original do modelo visual; preservar ped type, inteligência/tarefas, armas, stats e relações de grupo; validar modelos compatíveis com skeleton/animações; excluir cutscenes e entidades em missão até passar testes dedicados; fallback imediato ao modelo original quando streaming falhar.
- Próxima implementação deve começar com classes especiais não ligadas a missão (polícia/serviços públicos), com listas explícitas de modelos compatíveis e testes de perseguição, combate, atendimento e entrada/saída de veículos. Personagens de missão ficam para etapa posterior, pois são os mais propensos a depender de model IDs exatos.
- A implementação de NPCs especiais ainda não foi iniciada. A integração Rainbomizer agora é feita por arquivos-fonte completos, sem depender de hunks diff. A auditoria da nova estrutura passou; a compilação ARM64 e os testes no aparelho ainda precisam ser concluídos.
