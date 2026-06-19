# DressRental

**DressRental** é uma vitrine de portfólio para gestão de aluguel de vestidos e acessórios, criada para simular um sistema interno utilizado por lojas que precisam organizar clientes, estoque, contratos, vendas, aluguéis e processos operacionais.

O projeto tem foco em **front-end, experiência do usuário, organização de fluxos, componentização, responsividade e integração com backend**, demonstrando a construção de uma aplicação web com regras de negócio reais e ambiente completo via Docker.

## Sobre o projeto

O sistema foi desenvolvido para centralizar tarefas comuns de uma loja de aluguel de vestidos, reduzindo a dependência de controles manuais e facilitando o acompanhamento da operação no dia a dia.

Entre os principais fluxos estão:

* Login e acesso ao sistema
* Dashboard com visão geral da operação
* Gestão de clientes
* Gestão de anunciantes
* Gestão de vendedoras
* Cadastro e controle de itens
* Acompanhamento de aluguéis
* Controle de lavanderia
* Caixa e informações financeiras
* Configurações da loja
* Geração de contrato de locação com identidade fictícia

## Tecnologias utilizadas

### Front-end

* React
* JavaScript
* HTML
* CSS
* Componentização
* Interface responsiva
* Organização de telas e fluxos
* Validações e testes de interface

### Backend

* Python
* Django
* Django REST Framework
* API REST
* Regras de negócio
* Testes automatizados

### Banco de dados

* MySQL 5.6

### Ambiente e ferramentas

* Docker
* Docker Compose
* PowerShell
* Git
* GitHub

## Ambiente local

O ambiente completo sobe com Docker Compose e inclui:

| Serviço            | URL                   |
| ------------------ | --------------------- |
| Backend Django/DRF | http://localhost:8000 |
| Frontend React     | http://localhost:3000 |
| Banco MySQL        | localhost:3306        |

## Requisitos

Antes de rodar o projeto, instale:

* Docker Desktop
* PowerShell

## Como rodar o projeto

Na raiz do projeto, execute:

```powershell
.\run-project.ps1 -Detached -Build
```

Depois acesse:

```txt
http://localhost:3000
```

## Credenciais locais de teste

```txt
Usuário: admin
Senha: admin
```

## Ver logs do ambiente

```powershell
docker compose -f docker-compose.yml -f docker-compose.full.yml logs -f db app frontend
```

## Parar o ambiente

```powershell
docker compose -f docker-compose.yml -f docker-compose.full.yml down
```

## Recriar banco e volumes

Use este comando apenas quando quiser apagar os dados locais e recriar o ambiente do zero:

```powershell
.\run-project.ps1 -Reset -Detached -Build
```

## Testes úteis

### Backend

```powershell
docker compose -f docker-compose.yml -f docker-compose.full.yml exec -T app su -s /bin/sh tomcat7 -c "python manage.py test"
```

### Frontend

Rodar lint:

```powershell
docker compose -f docker-compose.yml -f docker-compose.full.yml exec -T frontend yarn lint
```

Rodar testes:

```powershell
docker compose -f docker-compose.yml -f docker-compose.full.yml exec -T frontend yarn test --watchAll=false
```

Gerar build:

```powershell
docker compose -f docker-compose.yml -f docker-compose.full.yml exec -T frontend yarn build
```

## Funcionalidades

### Login

Tela de autenticação para acesso ao ambiente interno do sistema.

![Login](docs/screenshots/00-login.png)

### Dashboard / Início

Visão geral da operação, com acesso rápido aos principais módulos e informações relevantes para acompanhamento da loja.

![Dashboard](docs/screenshots/01-dashboard.png)

### Anunciantes

Área para gerenciamento de anunciantes vinculados aos produtos e itens disponíveis na loja.

![Anunciantes](docs/screenshots/02-anunciantes.png)

### Clientes

Cadastro, listagem e visualização de informações dos clientes, facilitando o acompanhamento de histórico, compras e aluguéis.

![Clientes](docs/screenshots/03-clientes.png)

### Vendedoras

Gestão de vendedoras e informações relacionadas ao atendimento e operação comercial.

![Vendedoras](docs/screenshots/04-vendedoras.png)

### Itens

Cadastro e controle de vestidos, acessórios e demais peças disponíveis, com informações de status, disponibilidade e características do item.

![Itens](docs/screenshots/05-itens.png)

### Aluguéis

Acompanhamento dos pedidos de aluguel, incluindo status, prazos, valores e informações relacionadas ao contrato.

![Aluguéis](docs/screenshots/06-alugueis.png)

### Lavanderia

Controle de itens enviados, recebidos ou pendentes na lavanderia, apoiando a organização do ciclo de uso das peças.

![Lavanderia](docs/screenshots/07-lavanderia.png)

### Caixa / Financeiro

Área para acompanhamento financeiro, valores, movimentações e visão operacional do caixa.

![Caixa](docs/screenshots/08-caixa.png)

### Configurações

Tela de ajustes gerais do sistema e dados utilizados na operação.

![Configurações](docs/screenshots/09-configuracoes.png)

## Identidade fictícia e segurança para portfólio

Este projeto foi preparado como vitrine de portfólio. Por isso:

* A identidade utilizada no contrato é fictícia.
* A marca exibida no projeto é DressRental.
* Os dados empresariais, CNPJ e informações sensíveis foram substituídos por dados fictícios ou campos seguros.
* O projeto não expõe informações reais de clientes, empresas ou operação comercial.

## Estrutura de screenshots

Os prints das telas ficam em:

```txt
docs/screenshots
```

Para atualizar os prints:

1. Suba o ambiente local.
2. Acesse o sistema em `http://localhost:3000`.
3. Recapture as telas.
4. Substitua os arquivos na pasta `docs/screenshots`.

## Objetivo do projeto

Este projeto foi desenvolvido para demonstrar competências em:

* Desenvolvimento front-end
* Organização de interfaces complexas
* Componentização
* Responsividade
* Consistência visual
* Integração com backend
* Consumo de API REST
* Regras de negócio
* Testes e validações
* Dockerização de ambiente
* Construção de produto com foco no usuário final

## Status

Projeto em evolução para portfólio.

Próximas melhorias planejadas:

* Refinamento visual das telas
* Melhorias de responsividade
* Organização dos fluxos de contrato
* Ampliação dos testes de front-end
* Melhor documentação da API
* Deploy separado do front-end para visualização pública
