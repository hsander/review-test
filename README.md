# review-test

Тестовый NestJS-проект для отладки review-engine. Используется как целевой репозиторий, на котором создаются Merge Request и проверяется работа автоматического code review.

Собственной бизнес-логики не содержит — это проект-заглушка.

## Запуск

```bash
# Установка зависимостей
npm install

# Запуск в режиме разработки
npm run start:dev

# Сборка
npm run build

# Запуск production
npm run start:prod
```

## Тесты

```bash
npm run test          # unit
npm run test:e2e      # e2e
npm run test:cov      # coverage
```

## Lint / Format

```bash
npm run lint
npm run format
```
