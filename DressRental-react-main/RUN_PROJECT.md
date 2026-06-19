# Como rodar o projeto completo

Este projeto tem tres partes:

- MySQL 5.6 em `localhost:3306`
- Backend Django em `http://localhost:8000`
- Frontend React em `http://localhost:3000`

## Iniciar tudo

No PowerShell, a partir desta pasta:

```powershell
.\run-project.ps1 -Detached -Build
```

Depois abra:

```text
http://localhost:3000
```

## Ver logs

```powershell
docker compose -f docker-compose.yml -f docker-compose.full.yml logs -f db app frontend
```

Ou suba e acompanhe logs automaticamente:

```powershell
.\run-project.ps1 -Detached -Logs
```

## Parar tudo

```powershell
docker compose -f docker-compose.yml -f docker-compose.full.yml down
```

## Recriar banco e volumes do zero

Use isto quando quiser apagar os dados locais e reiniciar o ambiente:

```powershell
.\run-project.ps1 -Reset -Detached -Build
```
