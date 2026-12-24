-- Run in the Supabase SQL editor.
create extension if not exists vector;

create table if not exists categories (
  key text primary key,
  label text not null,
  singular text not null,
  code text not null,
  description text default '',
  cover_product_id text
);

create table if not exists products (
  id text primary key,
  name text not null,
  category text not null references categories(key),
  color text default '',
  material text default '',
  price numeric(10,2) default 0,
  image_url text,
  tags text[] default '{}',
  embedding vector(1280)        -- L2-normalised EfficientNetB0 features
);
create index if not exists products_category_idx on products(category);

-- Cosine k-NN against a product already in the catalogue.
create or replace function match_products(query_id text, match_count int default 5)
returns table (id text, name text, category text, color text, material text,
               price numeric, image_url text, tags text[], score float)
language sql stable as $$
  select p.id, p.name, p.category, p.color, p.material, p.price, p.image_url, p.tags,
         1 - (p.embedding <=> q.embedding) as score
  from products p, (select embedding from products where id = query_id) q
  where p.id <> query_id and p.embedding is not null and q.embedding is not null
  order by p.embedding <=> q.embedding
  limit match_count;
$$;

-- API uses the service_role key (bypasses RLS); lock the tables for anon/public clients.
alter table categories enable row level security;
alter table products enable row level security;
