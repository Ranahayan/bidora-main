# Bidora Documentation

## Documentation Index

| Document | Description |
|----------|-------------|
| [ARCHITECTURE.md](./ARCHITECTURE.md) | System architecture, diagrams, scalability guide |
| [TECH_STACK.md](./TECH_STACK.md) | Deep dive into technologies used and why |
| [../README.md](../README.md) | Project overview and quick start |

## Quick Links

### For Developers
- [Architecture Overview](./ARCHITECTURE.md#system-architecture)
- [Technology Decisions](./TECH_STACK.md#backend-technologies)
- [Removing Optional Dependencies](./TECH_STACK.md#removing-optional-dependencies)

### For DevOps / Deployment
- [Scalability Guide](./ARCHITECTURE.md#scalability-guide)
- [Deployment Options](./ARCHITECTURE.md#deployment-options)
- [Infrastructure Decision Matrix](./ARCHITECTURE.md#infrastructure-decision-matrix)

### Quick Reference: What Do I Need?

| Users | PostgreSQL | Redis | Celery | WebSockets | Est. Cost |
|-------|------------|-------|--------|------------|-----------|
| 1-1K | ✅ | ❌ | ❌ | ❌ | $0-20/mo |
| 1K-5K | ✅ | ⚠️ | ❌ | ❌ | $20-50/mo |
| 5K-10K | ✅ | ✅ | ⚠️ | ❌ | $50-150/mo |
| 10K-50K | ✅ | ✅ | ✅ | ⚠️ | $150-500/mo |
| 50K+ | ✅ | ✅ | ✅ | ✅ | $500+/mo |

✅ = Required | ⚠️ = Recommended | ❌ = Not needed

---

## Contributing to Documentation

When updating documentation:
1. Keep language clear and concise
2. Include code examples where helpful
3. Update the "Last Updated" date
4. Add to the index in this README if creating new docs
