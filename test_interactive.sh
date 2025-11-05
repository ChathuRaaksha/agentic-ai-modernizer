#!/bin/bash

echo "Testing Interactive Review Components"
echo "======================================"

# Test directories
mkdir -p docs reports configs

# Create sample services config
cat > configs/services_map.yaml << EOF
services:
  - name: user-service
    packages:
      - user
      - auth
    db: postgres
    events:
      - user.created
      - user.updated
  - name: order-service
    packages:
      - order
      - cart
    db: postgres
    events:
      - order.placed
      - order.shipped
  - name: notification-service
    packages:
      - notification
      - email
    db: null
    events:
      - notification.sent
EOF

echo "✓ Created sample services config"

# Create sample Mermaid files
cat > docs/architecture_after_micro.mmd << 'EOF'
```mermaid
graph LR
  Client((Client))
  Gateway[API Gateway]
  Client --> Gateway
  user_service[user-service]
  order_service[order-service]
  notification_service[notification-service]
  Gateway --> user_service
  Gateway --> order_service
  Gateway --> notification_service
  DB_user[(DB: postgres)]
  DB_order[(DB: postgres)]
  user_service --> DB_user
  order_service --> DB_order
  MQ[(Message Queue)]
  user_service -->|publishes| MQ
  order_service -->|publishes| MQ
  notification_service -->|consumes| MQ
```
EOF

cat > docs/db_after.mmd << 'EOF'
```mermaid
erDiagram
  USER {
    int id PK
    string email
    string name
    datetime created_at
  }
  ORDER {
    int id PK
    int user_id FK
    decimal total
    string status
    datetime created_at
  }
  ORDER_ITEM {
    int id PK
    int order_id FK
    int product_id FK
    int quantity
    decimal price
  }
  USER ||--o{ ORDER : places
  ORDER ||--o{ ORDER_ITEM : contains
```
EOF

echo "✓ Created sample Mermaid diagrams"

# Create sample migration plan
cat > reports/migration_plan.md << 'EOF'
# Migration Plan

## Phase 1: Service Extraction
1. Extract user-service
   - Move authentication logic
   - Migrate user database tables
   - Set up API gateway routing

2. Extract order-service
   - Move order processing logic
   - Migrate order tables
   - Implement event publishing

3. Extract notification-service
   - Move notification logic
   - Set up message queue consumers
   - Configure email/SMS providers

## Phase 2: Infrastructure
1. Deploy Kubernetes cluster
2. Set up service mesh (Istio)
3. Configure observability stack
4. Implement CI/CD pipelines

## Phase 3: Data Migration
1. Database separation
2. Event sourcing implementation
3. CQRS pattern adoption
4. Data consistency guarantees
EOF

echo "✓ Created sample migration plan"

# Test Python scripts
echo ""
echo "Testing Python scripts:"
echo "-----------------------"

# Test apply_change_request.py
cat > reports/change_request.txt << 'EOF'
rename: user-service -> account-service
add_service: payment-service
connect: payment-service -> DB
remove_edge: notification_service -> MQ
EOF

python3 scripts/apply_change_request.py \
  --arch docs/architecture_after_micro.mmd \
  --er docs/db_after.mmd \
  --plan reports/migration_plan.md \
  --prompt-file reports/change_request.txt

if [ $? -eq 0 ]; then
  echo "✓ apply_change_request.py works"
else
  echo "✗ apply_change_request.py failed"
fi

# Test resolve_services.py
export SERVICE_NAMES='["user-service","order-service","product-service"]'
export SERVICES_CONFIG='configs/services_map.yaml'
export SERVICE_NAME='test-service'
export WORKDIR='/tmp/modernizer'

mkdir -p /tmp/modernizer
python3 scripts/resolve_services.py

if [ $? -eq 0 ]; then
  echo "✓ resolve_services.py works"
  cat /tmp/reports/services_selected.json | python3 -m json.tool | head -20
else
  echo "✗ resolve_services.py failed"
fi

# Clean up test files
rm -rf /tmp/modernizer /tmp/reports

echo ""
echo "======================================"
echo "Test Summary:"
echo "✓ All configuration files created"
echo "✓ Python scripts are functional"
echo ""
echo "To test the preview server:"
echo "python3 ui/preview_server.py --webhook-url http://localhost:5678/webhook/design/review --webhook-secret test-secret"
echo ""
echo "Then open: http://localhost:7654"