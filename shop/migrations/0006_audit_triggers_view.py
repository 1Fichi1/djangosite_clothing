from django.db import migrations


SQL = r"""
-- Таблица аудита
CREATE TABLE IF NOT EXISTS shop_order_audit (
    id BIGSERIAL PRIMARY KEY,
    order_id BIGINT NOT NULL,
    action VARCHAR(20) NOT NULL,
    changed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    changed_by VARCHAR(150),
    old_status VARCHAR(50),
    new_status VARCHAR(50),
    old_total NUMERIC(10,2),
    new_total NUMERIC(10,2)
);

CREATE OR REPLACE FUNCTION shop_order_audit_fn() RETURNS TRIGGER AS $$
BEGIN
    IF (TG_OP = 'INSERT') THEN
        INSERT INTO shop_order_audit(order_id, action, changed_by, new_status, new_total)
        VALUES (NEW.id, 'INSERT', current_user, NEW.status, NEW.total_amount);
        RETURN NEW;
    ELSIF (TG_OP = 'UPDATE') THEN
        INSERT INTO shop_order_audit(order_id, action, changed_by, old_status, new_status, old_total, new_total)
        VALUES (NEW.id, 'UPDATE', current_user, OLD.status, NEW.status, OLD.total_amount, NEW.total_amount);
        RETURN NEW;
    ELSIF (TG_OP = 'DELETE') THEN
        INSERT INTO shop_order_audit(order_id, action, changed_by, old_status, old_total)
        VALUES (OLD.id, 'DELETE', current_user, OLD.status, OLD.total_amount);
        RETURN OLD;
    END IF;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_shop_order_audit ON shop_order;
CREATE TRIGGER trg_shop_order_audit
AFTER INSERT OR UPDATE OR DELETE ON shop_order
FOR EACH ROW EXECUTE FUNCTION shop_order_audit_fn();

CREATE OR REPLACE VIEW shop_top_products AS
SELECT
    oi.product_id,
    p.name,
    SUM(oi.quantity) AS total_qty,
    SUM(oi.quantity * oi.price) AS revenue
FROM shop_orderitem oi
JOIN shop_product p ON p.id = oi.product_id
JOIN shop_order o ON o.id = oi.order_id
WHERE o.status IN ('processing','shipped','delivered')
GROUP BY oi.product_id, p.name
ORDER BY revenue DESC;
"""


class Migration(migrations.Migration):

    dependencies = [
        ('shop', '0004_productdiscount_usersettings_and_more'),
    ]

    operations = [
        migrations.RunSQL(SQL),
    ]


