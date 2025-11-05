# Migration Plan (Draft)

## Target
- Runtime: Java 21
- Framework: Spring Boot 3.x
- Build: Maven with modern plugins
- Messaging: Replace legacy RabbitMQ usage with Spring for m/m or Kafka (phase decision)
- DB: Migrate drivers + HikariCP; ensure Flyway

## Checklist
- [ ] Inventory deprecated APIs/classes
- [ ] Update dependencies & plugins for Boot 3
- [ ] Spring Security config rewrite (if applicable)
- [ ] Validation: jakarta.* transition
- [ ] Observability: actuator endpoints, JSON logs
- [ ] Test fixes (JUnit5), maintain ≥ previous coverage
- [ ] Container: Multi-stage Dockerfile
- [ ] K8s: Deployment/Service/Ingress; probes
- [ ] Data-in-transit: TLS at ingress; mTLS plan (phase 2)

## Rollout Strategy
- Blue/Green or Canary via Ingress annotations
- Backout plan: retain v0/v1 tags for instant revert
