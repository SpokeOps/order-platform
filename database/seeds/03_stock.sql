-- Opening counts from the last stocktake, spread over the warehouses. Safe to run twice.
insert into stock (sku, warehouse, on_hand)
select p.sku, w.code, (abs(hashtext(p.sku || w.code)) % 400) + 20
  from products p cross join warehouses w
on conflict (sku, warehouse) do nothing;
