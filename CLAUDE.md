# review-test

Тестовый NestJS-проект-заглушка. Не содержит бизнес-логики.

## Назначение

Этот репозиторий используется как целевой проект для отладки **review-engine**:
- На нём создаются тестовые Merge Request в GitLab
- Review-engine выполняет автоматический code review этих MR
- Проверяется корректность комментариев, статусов, уведомлений

Менять код здесь нужно только для создания тестовых диффов в MR.

## Стек

- Node.js, TypeScript
- NestJS (стандартный starter)

## Команды

```bash
npm install            # зависимости
npm run start:dev      # dev-режим
npm run build          # сборка
npm run start:prod     # production
npm run test           # unit-тесты
npm run test:e2e       # e2e-тесты
npm run lint           # линтер
npm run format         # prettier
```
