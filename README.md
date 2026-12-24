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
