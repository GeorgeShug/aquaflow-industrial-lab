# AquaFlow — Industrial Automation Lab

Projeto educacional de Automação Industrial e integração OT/IT,
desenvolvido por George Shug Sakihama.

## Objetivos

- Estudar instrumentação industrial.
- Simular processos de vazão e nível.
- Compreender comandos, estados e intertravamentos.
- Evoluir para CLP virtual, comunicação industrial e SCADA.

## Primeira versão

- Reservatório virtual de 100 litros.
- Simulação do balanço de vazão.
- Controle manual da bomba.
- Comandos de partida e parada.
- Alarme e bloqueio por nível alto.
- Reset condicionado ao nível do reservatório.

## Executar

Python 3.12, sem dependências externas.

    python3 simulador.py
    python3 controle.py

## Próximas etapas

- Controle automático.
- Testes automatizados.
- Lógica Ladder e Structured Text.
- API de telemetria.
- Dashboard SCADA.
- Modbus TCP e MQTT em ambiente simulado.

## Segurança

Todos os parâmetros são fictícios e educacionais.
O projeto não controla equipamentos reais nem substitui
sistemas industriais de proteção e segurança.

## Controle automatico v2

- Controlador orientado a objetos.
- Histerese entre 30% e 80%.
- Intertravamento por nivel critico de 95%.
- Reset condicionado ao nivel.
- Modelo fisico de reservatorio de 100 litros.
- Vazoes de entrada e saida em litros por minuto.
- Amostragem virtual de 10 segundos.
- Correcao de imprecisoes numericas.
- Nove testes automatizados aprovados.

### Executar o controle automatico

    python3 controle_auto.py

### Executar os testes

    python3 -m unittest -v

### Validacao do ciclo automatico

- 120 ciclos em 20 minutos simulados.
- Partida aos 30%.
- Parada aos 80%.
- Ciclo completo de 15 minutos.

Simulacao exclusivamente educacional, sem conexao
com equipamentos industriais reais.
