import { requireStaff } from "@/lib/admin-session";
import { formatCOP } from "@/lib/format";
import { getProducts } from "@/lib/server-api";

export const dynamic = "force-dynamic";

export default async function InventarioPage() {
  const { access } = await requireStaff();
  const products = await getProducts(access);
  const lowStock = products.filter(
    (product) => product.is_active && product.stock <= product.minimum_stock,
  );

  return (
    <div className="space-y-8">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-[0.24em] text-gold">
            Inventario
          </p>
          <h1 className="mt-2 font-display text-4xl font-semibold">Productos</h1>
          <p className="mt-1 text-sm text-muted">
            {products.length} {products.length === 1 ? "producto" : "productos"} ·{" "}
            {lowStock.length} por reabastecer
          </p>
        </div>
      </header>

      {products.length === 0 ? (
        <p className="rounded-lg border border-dashed border-white/15 px-5 py-12 text-center text-sm text-muted">
          Aún no hay productos registrados. Agrégalos desde el admin de Django o la API.
        </p>
      ) : (
        <div className="overflow-x-auto rounded-lg border border-white/10">
          <table className="w-full min-w-[720px] text-left text-sm">
            <thead className="bg-white/5 text-[10px] uppercase tracking-[0.12em] text-muted">
              <tr>
                <th className="px-4 py-3 font-semibold">Producto</th>
                <th className="px-4 py-3 font-semibold">SKU</th>
                <th className="px-4 py-3 font-semibold">Unidad</th>
                <th className="px-4 py-3 text-right font-semibold">Costo</th>
                <th className="px-4 py-3 text-right font-semibold">Precio</th>
                <th className="px-4 py-3 text-right font-semibold">Stock</th>
                <th className="px-4 py-3 text-right font-semibold">Mínimo</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/10">
              {products.map((product) => {
                const low = product.is_active && product.stock <= product.minimum_stock;
                return (
                  <tr key={product.id}>
                    <td className="px-4 py-3">
                      <span className="font-medium text-pearl">{product.name}</span>
                      {!product.is_active && (
                        <span className="ml-2 text-[10px] uppercase tracking-[0.1em] text-muted">
                          inactivo
                        </span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-muted">{product.sku || "—"}</td>
                    <td className="px-4 py-3 text-muted">{product.unit}</td>
                    <td className="px-4 py-3 text-right text-muted">
                      {formatCOP(product.cost)}
                    </td>
                    <td className="px-4 py-3 text-right text-champagne">
                      {formatCOP(product.price)}
                    </td>
                    <td className="px-4 py-3 text-right">
                      <span
                        className={`inline-flex rounded-full border px-2.5 py-1 text-[10px] font-semibold ${
                          low
                            ? "border-amber-400/30 bg-amber-400/10 text-amber-200"
                            : "border-emerald-400/20 bg-emerald-400/5 text-emerald-200"
                        }`}
                      >
                        {product.stock}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-right text-muted">
                      {product.minimum_stock}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
