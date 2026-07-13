document.addEventListener('DOMContentLoaded', () => {
    // Referencias de navegación principal
    const sectionLogin = document.getElementById('view-login');
    const sectionMainApp = document.getElementById('view-main-app');

    // Referencias de vistas internas
    const appViews = {
        'dashboard': document.getElementById('app-dashboard'),
        'inventario': document.getElementById('app-inventario'),
        'ventas': document.getElementById('app-ventas'),
        'reportes': document.getElementById('app-reportes'),
        'proveedores': document.getElementById('app-proveedores')
    };

    // Estado global en cliente
    let token = localStorage.getItem('auth_token');
    let products = [];
    let cart = [];
    let suppliers = [];
    let currentSearchTerm = '';
    let currentPage = 1;
    const itemsPerPage = 5;

    // Inicializar la aplicación evaluando token
    function init() {
        if (token) {
            navigateTo('main');
        } else {
            navigateTo('login');
        }
    }

    // Navegación estructural
    window.navigateTo = function(viewName) {
        sectionLogin.classList.add('hidden');
        sectionMainApp.classList.add('hidden');

        if (viewName === 'login') {
            sectionLogin.classList.remove('hidden');
        } else if (viewName === 'main') {
            sectionMainApp.classList.remove('hidden');
            switchAppView('dashboard');
        }
    };

    // Alternar Vistas del Panel
    window.switchAppView = function(viewName) {
        Object.values(appViews).forEach(view => {
            if (view) {
                view.classList.add('hidden');
                if (view.id === 'app-ventas') view.classList.remove('flex');
            }
        });

        if (appViews[viewName]) {
            appViews[viewName].classList.remove('hidden');
            if (viewName === 'ventas') {
                appViews[viewName].classList.add('flex');
            }
        }

        // Mostrar u ocultar buscador superior
        const topSearchBar = document.getElementById('top-search-bar');
        if (topSearchBar) {
            if (viewName === 'inventario' || viewName === 'ventas') {
                topSearchBar.classList.remove('hidden');
            } else {
                topSearchBar.classList.add('hidden');
            }
        }

        // Actualizar estado de links del Sidebar
        document.querySelectorAll('.sidebar-link').forEach(link => {
            link.classList.remove('active-link');
            if (link.dataset.target === viewName) {
                link.classList.add('active-link');
            }
        });

        // Recargar datos específicos
        if (viewName === 'dashboard') cargarDashboard();
        if (viewName === 'inventario') cargarInventario();
        if (viewName === 'ventas') cargarVentasView();
        if (viewName === 'reportes') cargarReportes();
        if (viewName === 'proveedores') cargarProveedoresView();
    };

    // Modales de UI
    window.openModal = function(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) modal.classList.remove('hidden');
    };

    window.closeModal = function(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) modal.classList.add('hidden');
    };

    // Autenticación de Administrador
    const formLogin = document.getElementById('form-login');
    if (formLogin) {
        formLogin.addEventListener('submit', async (e) => {
            e.preventDefault();
            const email = document.getElementById('login-email').value;
            const password = document.getElementById('login-password').value;
            const errorMsg = document.getElementById('login-error-message');

            errorMsg.classList.add('hidden');

            try {
                const response = await fetch('/api/login', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email, password })
                });
                const resData = await response.json();
                if (response.ok && resData.success) {
                    token = resData.token;
                    localStorage.setItem('auth_token', token);
                    navigateTo('main');
                } else {
                    errorMsg.innerText = resData.error || 'Acceso fallido';
                    errorMsg.classList.remove('hidden');
                }
            } catch (err) {
                errorMsg.innerText = 'Error al conectar con el servidor API.';
                errorMsg.classList.remove('hidden');
            }
        });
    }

    window.logout = function() {
        token = null;
        localStorage.removeItem('auth_token');
        cart = [];
        navigateTo('login');
    };

    // Buscador Global en Tiempo Real
    const searchInput = document.getElementById('search-input');
    if (searchInput) {
        searchInput.addEventListener('input', (e) => {
            currentSearchTerm = e.target.value.toLowerCase();
            currentPage = 1;
            
            const activeLink = document.querySelector('.sidebar-link.active-link');
            const currentView = activeLink ? activeLink.dataset.target : '';
            
            if (currentView === 'inventario') renderInventory();
            if (currentView === 'ventas') renderFrequentProducts();
        });
    }

    // ==========================================
    // SECCIÓN 1: INVENTARIO (CRUD)
    // ==========================================
    async function cargarInventario() {
        try {
            const response = await fetch('/api/productos');
            products = await response.json();
            renderInventory();
            actualizarMetricasInventario();
        } catch (err) {
            console.error('Error al cargar inventario:', err);
        }
    }

    function renderInventory() {
        const tableBody = document.querySelector('#inventory-table tbody');
        if (!tableBody) return;

        let filtered = products;
        if (currentSearchTerm) {
            filtered = products.filter(p =>
                (p.name && p.name.toLowerCase().includes(currentSearchTerm)) ||
                (p.category && p.category.toLowerCase().includes(currentSearchTerm)) ||
                (p.type && p.type.toLowerCase().includes(currentSearchTerm))
            );
        }

        const totalPages = Math.ceil(filtered.length / itemsPerPage) || 1;
        if (currentPage > totalPages) currentPage = totalPages;
        if (currentPage < 1) currentPage = 1;

        const startIndex = (currentPage - 1) * itemsPerPage;
        const productsToRender = filtered.slice(startIndex, startIndex + itemsPerPage);

        tableBody.innerHTML = '';
        productsToRender.forEach(p => {
            // Semáforo de stock determinado por la lógica de inventario
            let stockBadge = '🟢';
            let stockClass = 'text-teal-900';
            if (p.alertaStock === 'roja') {
                stockBadge = '🔴';
                stockClass = 'text-error font-bold';
            } else if (p.alertaStock === 'naranja') {
                stockBadge = '🟠';
                stockClass = 'text-orange-600 font-bold';
            }

            // Alerta de vencimiento determinada por la lógica interna
            let vencBadge = '🟢';
            let vencClass = 'text-slate-700';
            if (p.alertaVencimiento === 'roja') {
                vencBadge = '🔴';
                vencClass = 'text-error font-bold';
            } else if (p.alertaVencimiento === 'naranja') {
                vencBadge = '🟠';
                vencClass = 'text-orange-600 font-bold';
            }

            // Descuento determinado por la lógica de precios
            let precioHtml = `<span>S/. ${p.price.toFixed(2)}</span>`;
            if (p.descuentoProlog > 0) {
                const precioDesc = p.price * (1 - (p.descuentoProlog / 100));
                precioHtml = `
                    <div class="flex flex-col items-center">
                        <span class="line-through text-xs text-slate-400">S/. ${p.price.toFixed(2)}</span>
                        <span class="text-primary font-bold">S/. ${precioDesc.toFixed(2)}</span>
                        <span class="bg-red-100 text-red-700 text-[10px] px-1.5 py-0.5 rounded font-black mt-1">${p.descuentoProlog}% OFF</span>
                    </div>
                `;
            }

            const tr = document.createElement('tr');
            tr.className = 'hover:bg-surface-container-low transition-colors';
            tr.innerHTML = `
                <td class="px-6 py-4 font-semibold text-on-surface">${p.name} ${p.presentation || ''}</td>
                <td class="px-6 py-4 text-center">
                    <span class="px-3 py-1 bg-secondary-container/30 text-on-secondary-container rounded-full text-xs font-semibold">${p.category}</span>
                </td>
                <td class="px-6 py-4 text-center">
                    <span class="px-2 py-0.5 bg-slate-100 text-slate-500 rounded text-xs">${p.type || 'no retornable'}</span>
                </td>
                <td class="px-6 py-4 text-center ${stockClass}">${stockBadge} ${p.stock}</td>
                <td class="px-6 py-4 text-center ${vencClass}">${vencBadge} ${p.dueDate || 'N/A'}</td>
                <td class="px-6 py-4 text-center">${precioHtml}</td>
                <td class="px-6 py-4 text-center">
                    <button onclick="editProduct(${p.id})" class="text-slate-400 hover:text-primary transition-all p-1"><span class="material-symbols-outlined text-sm">edit</span></button>
                    <button onclick="deleteProduct(${p.id})" class="text-slate-400 hover:text-tertiary transition-all p-1 ml-1"><span class="material-symbols-outlined text-sm">delete</span></button>
                </td>
            `;
            tableBody.appendChild(tr);
        });

        // Actualizar paginación
        document.getElementById('pagination-info').innerText = `Página ${currentPage} de ${totalPages}`;
        document.getElementById('btn-prev-page').disabled = (currentPage === 1);
        document.getElementById('btn-next-page').disabled = (currentPage === totalPages);
    };

    document.getElementById('btn-prev-page').onclick = () => { if (currentPage > 1) { currentPage--; renderInventory(); } };
    document.getElementById('btn-next-page').onclick = () => { if (currentPage < 1) return; if (currentPage < Math.ceil(products.length / itemsPerPage)) { currentPage++; renderInventory(); } };

    function actualizarMetricasInventario() {
        document.getElementById('inv-total-productos').innerText = products.length;
        const totalVal = products.reduce((acc, p) => acc + (p.stock * p.price), 0);
        document.getElementById('inv-valor-total').innerText = `S/. ${totalVal.toFixed(2)}`;
        const agotados = products.filter(p => p.stock === 0).length;
        document.getElementById('inv-productos-agotados').innerText = agotados;
    }

    // CRUD: Agregar Producto
    const formAddProduct = document.getElementById('form-add-product');
    if (formAddProduct) {
        formAddProduct.addEventListener('submit', async (e) => {
            e.preventDefault();
            const name = document.getElementById('add-product-name').value;
            const presentation = document.getElementById('add-product-size').value;
            const price = parseFloat(document.getElementById('add-product-price').value);
            const stock = parseInt(document.getElementById('add-product-stock').value);
            const category = document.getElementById('add-product-category').value;
            const dueDate = document.getElementById('add-product-date').value;
            const type = document.getElementById('add-product-type').value;

            try {
                const response = await fetch('/api/productos', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ name, presentation, price, stock, category, dueDate, type })
                });
                if (response.ok) {
                    closeModal('modal-add-product');
                    formAddProduct.reset();
                    cargarInventario();
                } else {
                    const err = await response.json();
                    alert(err.error || 'Error al guardar');
                }
            } catch (err) {
                alert('Error al conectar con la API');
            }
        });
    }

    // CRUD: Editar Producto
    let currentEditingId = null;
    window.editProduct = function(id) {
        const prod = products.find(p => p.id === id);
        if (!prod) return;

        currentEditingId = id;
        document.getElementById('edit-product-name').value = prod.name;
        document.getElementById('edit-product-size').value = prod.presentation || '';
        document.getElementById('edit-product-price').value = prod.price;
        document.getElementById('edit-product-stock').value = prod.stock;
        document.getElementById('edit-product-category').value = prod.category;
        document.getElementById('edit-product-date').value = prod.dueDate || '';
        document.getElementById('edit-product-type').value = prod.type || '';

        openModal('modal-edit-product');
    };

    const formEditProduct = document.getElementById('form-edit-product');
    if (formEditProduct) {
        formEditProduct.addEventListener('submit', async (e) => {
            e.preventDefault();
            const name = document.getElementById('edit-product-name').value;
            const presentation = document.getElementById('edit-product-size').value;
            const price = parseFloat(document.getElementById('edit-product-price').value);
            const stock = parseInt(document.getElementById('edit-product-stock').value);
            const category = document.getElementById('edit-product-category').value;
            const dueDate = document.getElementById('edit-product-date').value;
            const type = document.getElementById('edit-product-type').value;

            try {
                const response = await fetch(`/api/productos/${currentEditingId}`, {
                    method: 'PUT',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ name, presentation, price, stock, category, dueDate, type })
                });
                if (response.ok) {
                    closeModal('modal-edit-product');
                    cargarInventario();
                }
            } catch (err) {
                alert('Error al editar');
            }
        });
    }

    // CRUD: Eliminar Producto
    window.deleteProduct = async function(id) {
        if (confirm('¿Seguro que deseas eliminar este producto permanentemente?')) {
            try {
                const response = await fetch(`/api/productos/${id}`, { method: 'DELETE' });
                if (response.ok) {
                    cargarInventario();
                }
            } catch (err) {
                alert('Error al eliminar');
            }
        }
    };


    // ==========================================
    // SECCIÓN 2: VENTAS (CARRITO)
    // ==========================================
    async function cargarVentasView() {
        try {
            const response = await fetch('/api/productos');
            products = await response.json();
            renderFrequentProducts();
            renderCart();
        } catch (err) {
            console.error(err);
        }
    }

    function renderFrequentProducts() {
        const grid = document.getElementById('frequent-products-grid');
        if (!grid) return;

        let filtered = products;
        if (currentSearchTerm) {
            filtered = products.filter(p =>
                p.name.toLowerCase().includes(currentSearchTerm) ||
                p.category.toLowerCase().includes(currentSearchTerm)
            );
        }
        // Tomar primeros 8 para la terminal de caja rápida
        const displayList = filtered.slice(0, 8);

        grid.innerHTML = '';
        displayList.forEach(p => {
            let stockHtml = '';
            let btnClass = 'mt-auto w-full py-2 text-xs bg-primary/10 text-primary font-bold rounded-lg hover:bg-primary hover:text-white transition-colors';
            let btnDisabled = '';

            // Evaluar alertas de stock representadas en semáforo
            if (p.alertaStock === 'roja') {
                stockHtml = `<p class="text-xs mb-2 text-red-600 font-bold">Agotado 🔴</p>`;
                btnDisabled = 'disabled';
                btnClass = 'mt-auto w-full py-2 text-xs bg-slate-100 text-slate-400 font-bold rounded-lg cursor-not-allowed';
            } else if (p.alertaStock === 'naranja') {
                stockHtml = `<p class="text-xs mb-2 text-orange-600">Stock Crítico: ${p.stock} 🟠</p>`;
            } else {
                stockHtml = `<p class="text-xs mb-2 text-slate-500">Stock: ${p.stock} 🟢</p>`;
            }

            // Mostrar el precio neto del descuento lógico
            let priceHtml = `<p class="text-primary font-bold mb-1">S/. ${p.price.toFixed(2)}</p>`;
            if (p.descuentoProlog > 0) {
                const finalPrice = p.price * (1 - (p.descuentoProlog / 100));
                priceHtml = `
                    <div class="mb-1 text-center">
                        <span class="line-through text-xs text-slate-400">S/. ${p.price.toFixed(2)}</span>
                        <span class="text-primary font-bold block">S/. ${finalPrice.toFixed(2)}</span>
                        <span class="bg-red-100 text-red-700 text-[10px] px-2 py-0.5 rounded font-black inline-block mt-0.5">${p.descuentoProlog}% OFF</span>
                    </div>
                `;
            }

            const typeTag = p.type ? `<span class="px-2 py-0.5 bg-secondary/10 text-secondary border border-secondary/20 rounded text-[9px] font-bold">${p.type}</span>` : '';

            const card = document.createElement('div');
            card.className = 'product-card bg-surface-container-lowest p-4 rounded-xl shadow-sm text-center flex flex-col justify-between';
            card.innerHTML = `
                <div class="flex justify-between items-center mb-2">
                    <span class="text-[10px] text-slate-400 font-bold uppercase">${p.category}</span>
                    ${typeTag}
                </div>
                <div class="mb-3">
                    <img src="${p.img}" class="h-24 w-full object-cover rounded-md mb-2 bg-surface-container-low ${p.stock === 0 ? 'opacity-50' : ''}">
                    <p class="font-bold text-sm leading-tight mb-1 truncate">${p.name}</p>
                    <p class="text-xs text-slate-400 mb-1">${p.presentation || ''}</p>
                    ${priceHtml}
                    ${stockHtml}
                </div>
                <button onclick="addToCart(${p.id})" ${btnDisabled} class="${btnClass}">Agregar</button>
            `;
            grid.appendChild(card);
        });
    }

    window.addToCart = function(id) {
        const prod = products.find(p => p.id === id);
        if (!prod) return;

        const cartItem = cart.find(c => c.id === id);
        if (cartItem) {
            if (cartItem.qty < prod.stock) {
                cartItem.qty++;
            } else {
                alert('No se puede añadir más del stock físico actual.');
            }
        } else {
            if (prod.stock > 0) {
                cart.push({ ...prod, qty: 1 });
            } else {
                alert('Fuera de stock.');
            }
        }
        renderCart();
    };

    window.updateCartQty = function(id, delta) {
        const cartItem = cart.find(c => c.id === id);
        if (!cartItem) return;

        const prod = products.find(p => p.id === id);
        const newQty = cartItem.qty + delta;

        if (newQty <= 0) {
            cart = cart.filter(c => c.id !== id);
        } else if (newQty <= prod.stock) {
            cartItem.qty = newQty;
        } else {
            alert('Excede el stock disponible.');
        }
        renderCart();
    };

    function renderCart() {
        const cartContainer = document.getElementById('cart-items');
        const cartTotalSpan = document.getElementById('cart-total');
        if (!cartContainer || !cartTotalSpan) return;

        cartContainer.innerHTML = '';
        let total = 0.0;

        cart.forEach(item => {
            const finalPrice = item.price * (1 - (item.descuentoProlog / 100));
            const subtotal = finalPrice * item.qty;
            total += subtotal;

            const div = document.createElement('div');
            div.className = 'flex justify-between items-center bg-surface-container-low p-2 rounded-lg';
            div.innerHTML = `
                <div class="flex-1 min-w-0 pr-2">
                    <p class="text-sm font-bold truncate">${item.name} ${item.presentation || ''}</p>
                    <p class="text-xs text-slate-500">S/. ${finalPrice.toFixed(2)} ${item.descuentoProlog > 0 ? '(Descuento)' : ''}</p>
                </div>
                <div class="flex items-center gap-2 bg-white px-2 py-1 rounded-full shadow-sm shrink-0">
                    <button type="button" onclick="updateCartQty(${item.id}, -1)" class="w-5 h-5 flex text-primary hover:bg-surface-container rounded-full items-center justify-center transition-colors"><span class="material-symbols-outlined text-[14px]">remove</span></button>
                    <span class="text-xs font-bold w-4 text-center">${item.qty}</span>
                    <button type="button" onclick="updateCartQty(${item.id}, 1)" class="w-5 h-5 flex text-primary hover:bg-surface-container rounded-full items-center justify-center transition-colors"><span class="material-symbols-outlined text-[14px]">add</span></button>
                </div>
            `;
            cartContainer.appendChild(div);
        });

        if (cart.length === 0) {
            cartContainer.innerHTML = '<p class="text-xs text-slate-400 text-center py-8">El carrito está vacío.</p>';
        }

        cartTotalSpan.innerText = `S/. ${total.toFixed(2)}`;
    }

    // Finalizar la compra contra el backend API (el cual evalúa Prolog)
    const formSale = document.getElementById('form-sale');
    if (formSale) {
        formSale.addEventListener('submit', async (e) => {
            e.preventDefault();
            if (cart.length === 0) {
                alert('El carrito está vacío.');
                return;
            }

            // Mapear al cuerpo esperado por la API
            const reqBody = {
                productos: cart.map(item => ({ id: item.id, qty: item.qty }))
            };

            try {
                const response = await fetch('/api/ventas', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(reqBody)
                });
                const resData = await response.json();
                
                if (response.ok) {
                    alert(`Venta cobrada exitosamente.\nTotal Neto: S/. ${resData.transaccion.total.toFixed(2)}`);
                    cart = [];
                    cargarVentasView();
                } else {
                    alert(resData.error || 'La validación del motor de reglas falló.');
                }
            } catch (err) {
                alert('Error al procesar la venta en la API.');
            }
        });
    }


    // ==========================================
    // SECCIÓN 3: REPORTES (INTEGRACIÓN CON SCALA)
    // ==========================================
    window.cargarReportes = async function() {
        const salesTotalNode = document.getElementById('rep-ventas-totales');
        const invTotalNode = document.getElementById('rep-valor-inventario');
        const salesCountNode = document.getElementById('rep-cantidad-ventas');
        const catContainer = document.getElementById('rep-ventas-categorias-container');
        const criticalList = document.getElementById('rep-inventario-critico-list');

        if (!salesTotalNode) return;

        salesTotalNode.innerText = 'Calculando...';
        invTotalNode.innerText = 'Calculando...';

        try {
            const response = await fetch('/api/reportes');
            const data = await response.json();

            // Renderizar los valores calculados funcionalmente por Scala
            salesTotalNode.innerText = `S/. ${data.valor_total_inventario ? data.ventas_totales_dia.toFixed(2) : '0.00'}`;
            invTotalNode.innerText = `S/. ${data.valor_total_inventario ? data.valor_total_inventario.toFixed(2) : '0.00'}`;
            salesCountNode.innerText = `Transacciones calculadas: ${data.cantidad_ventas}`;

            // Renderizar desglose por categoría (Scala groupBy)
            catContainer.innerHTML = '';
            const catMap = data.ventas_por_categoria || {};
            const catKeys = Object.keys(catMap);
            
            if (catKeys.length === 0) {
                catContainer.innerHTML = '<p class="text-xs text-slate-400">Sin transacciones registradas.</p>';
            } else {
                catKeys.forEach(cat => {
                    const val = catMap[cat];
                    const div = document.createElement('div');
                    div.className = 'space-y-1';
                    div.innerHTML = `
                        <div class="flex justify-between text-sm font-semibold text-slate-700">
                            <span>${cat}</span>
                            <span>S/. ${val.toFixed(2)}</span>
                        </div>
                        <div class="w-full bg-slate-100 h-2 rounded-full overflow-hidden">
                            <div class="bg-primary h-full rounded-full" style="width: ${Math.min((val/Math.max(1, data.ventas_totales_dia))*100, 100)}%"></div>
                        </div>
                    `;
                    catContainer.appendChild(div);
                });
            }

            // Renderizar lista crítica filtrada por Scala (filter stock < 10)
            criticalList.innerHTML = '';
            const critItems = data.productos_bajo_stock || [];
            if (critItems.length === 0) {
                criticalList.innerHTML = '<li class="py-3 text-xs text-teal-800 font-semibold text-center">🟢 Todo el stock está correcto.</li>';
            } else {
                critItems.forEach(p => {
                    const li = document.createElement('li');
                    li.className = 'py-3 flex justify-between items-center text-sm';
                    li.innerHTML = `
                        <span class="font-semibold text-slate-700">${p.name}</span>
                        <span class="px-2 py-0.5 bg-red-100 text-red-700 rounded text-xs font-bold">Stock: ${p.stock}</span>
                    `;
                    criticalList.appendChild(li);
                });
            }

        } catch (err) {
            console.error('Error al generar reportes:', err);
            salesTotalNode.innerText = 'S/. 0.00 (Error)';
        }
    };


    // ==========================================
    // SECCIÓN 4: PROVEEDORES (ORDENES)
    // ==========================================
    let currentProviderOrder = [];

    async function cargarProveedoresView() {
        try {
            // Cargar proveedores
            const resProv = await fetch('/api/proveedores');
            suppliers = await resProv.json();
            
            // Cargar productos para datalist
            const resProd = await fetch('/api/productos');
            products = await resProd.json();

            renderSuppliersList();
            renderProviderDropdowns();
        } catch (err) {
            console.error(err);
        }
    }

    function renderSuppliersList() {
        const container = document.getElementById('proveedores-list-container');
        if (!container) return;

        container.innerHTML = '';
        suppliers.forEach(prov => {
            // Mostrar estrella dorada si el proveedor es recomendado por el sistema
            const recBadge = prov.recomendadoProlog 
                ? `<span class="bg-yellow-100 text-yellow-800 border border-yellow-300 px-2 py-0.5 rounded text-[10px] font-black shrink-0 flex items-center gap-1">⭐ Recomendado</span>`
                : '';

            const div = document.createElement('div');
            div.className = 'flex items-center justify-between p-3 bg-surface rounded-xl border border-slate-200/40';
            div.innerHTML = `
                <div class="flex-1 min-w-0 pr-2">
                    <span class="font-bold text-slate-800 text-sm block truncate">${prov.name}</span>
                    <span class="text-xs text-slate-400 block">${prov.category} | Rating: ${prov.rating.toFixed(1)}</span>
                    <span class="text-[11px] text-slate-500 block mt-1">Gasto total: S/. ${prov.gasto.toFixed(2)}</span>
                </div>
                ${recBadge}
            `;
            container.appendChild(div);
        });
    }

    function renderProviderDropdowns() {
        const selectName = document.getElementById('provider-name');
        const datalist = document.getElementById('proveedores-products');
        
        if (selectName) {
            selectName.innerHTML = '';
            suppliers.forEach(prov => {
                const opt = document.createElement('option');
                opt.value = prov.name;
                opt.innerText = `${prov.name} (${prov.category})`;
                selectName.appendChild(opt);
            });
        }

        if (datalist) {
            datalist.innerHTML = '';
            products.forEach(p => {
                const opt = document.createElement('option');
                opt.value = p.name;
                datalist.appendChild(opt);
            });
        }
    }

    window.addProviderProduct = function() {
        const nameInput = document.getElementById('provider-product');
        const qtyInput = document.getElementById('provider-qty');
        const costInput = document.getElementById('provider-cost');

        const name = nameInput.value.trim();
        const qty = parseInt(qtyInput.value);
        const cost = parseFloat(costInput.value);

        if (!name || isNaN(qty) || qty <= 0 || isNaN(cost) || cost <= 0) {
            alert('Por favor completa todos los campos del producto correctamente.');
            return;
        }

        currentProviderOrder.push({ name, qty, cost });
        renderProviderOrderList();

        // Resetear inputs locales
        nameInput.value = '';
        qtyInput.value = '';
        costInput.value = '';
    };

    window.removeProviderProduct = function(idx) {
        currentProviderOrder.splice(idx, 1);
        renderProviderOrderList();
    };

    function renderProviderOrderList() {
        const container = document.getElementById('provider-added-products');
        const totalSpan = document.getElementById('provider-total-cost');
        if (!container || !totalSpan) return;

        container.innerHTML = '';
        let total = 0.0;

        currentProviderOrder.forEach((item, index) => {
            const subtotal = item.qty * item.cost;
            total += subtotal;

            const div = document.createElement('div');
            div.className = 'flex justify-between items-center bg-white border border-slate-100 p-3 rounded-lg text-sm';
            div.innerHTML = `
                <div class="flex-1 min-w-0">
                    <span class="font-bold text-slate-800 truncate block">${item.name}</span>
                    <span class="text-xs text-slate-400">Cant: ${item.qty} a S/. ${item.cost.toFixed(2)} c/u</span>
                </div>
                <div class="font-headline font-bold text-primary mr-4 shrink-0">S/. ${subtotal.toFixed(2)}</div>
                <button type="button" onclick="removeProviderProduct(${index})" class="text-error hover:text-tertiary transition-colors"><span class="material-symbols-outlined text-[18px]">delete</span></button>
            `;
            container.appendChild(div);
        });

        totalSpan.innerText = `S/. ${total.toFixed(2)}`;
    }
    // Asignar alias
    window.renderProviderOrderList = renderProviderOrderList;

    // Registrar Orden del Proveedor en el Backend
    const formProviders = document.getElementById('form-proveedores');
    if (formProviders) {
        formProviders.addEventListener('submit', async (e) => {
            e.preventDefault();
            const providerName = document.getElementById('provider-name').value;
            const dateRec = document.getElementById('provider-date').value;

            if (currentProviderOrder.length === 0) {
                alert('La orden de compra no tiene productos agregados.');
                return;
            }

            const reqBody = {
                proveedor: providerName,
                fecha: dateRec,
                productos: currentProviderOrder
            };

            try {
                const response = await fetch('/api/proveedores/orden', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(reqBody)
                });
                if (response.ok) {
                    alert('Recepción de orden guardada correctamente y sincronizada en el inventario.');
                    currentProviderOrder = [];
                    renderProviderOrderList();
                    formProviders.reset();
                    cargarProveedoresView();
                } else {
                    alert('Error al registrar la orden');
                }
            } catch (err) {
                alert('Error al conectar con la API de proveedores');
            }
        });
    }

    const formAddSupplier = document.getElementById('form-add-supplier');
    if (formAddSupplier) {
        formAddSupplier.addEventListener('submit', async (e) => {
            e.preventDefault();
            const supplierName = document.getElementById('add-supplier-name').value.trim();
            const supplierCategory = document.getElementById('add-supplier-category').value;
            const supplierRating = parseFloat(document.getElementById('add-supplier-rating').value) || 0.0;
            const supplierGasto = parseFloat(document.getElementById('add-supplier-gasto').value) || 0.0;

            if (!supplierName) {
                alert('El nombre del proveedor es requerido.');
                return;
            }

            try {
                const response = await fetch('/api/proveedores', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        name: supplierName,
                        category: supplierCategory,
                        rating: supplierRating,
                        gasto: supplierGasto
                    })
                });
                const data = await response.json();
                if (response.ok) {
                    alert('Proveedor creado correctamente.');
                    formAddSupplier.reset();
                    closeModal('modal-add-supplier');
                    cargarProveedoresView();
                } else {
                    alert(data.error || 'Error al crear el proveedor.');
                }
            } catch (err) {
                alert('Error al conectar con el servidor.');
            }
        });
    }


    // ==========================================
    // SECCIÓN 5: DASHBOARD Y NOTIFICACIONES
    // ==========================================
    async function cargarDashboard() {
        try {
            // Obtener productos
            const resProd = await fetch('/api/productos');
            products = await resProd.json();
            
            // Obtener reportes
            const resRep = await fetch('/api/reportes');
            const dataRep = await resRep.json();

            // Settear ventas totales de hoy
            document.getElementById('dashboard-ventas-dia').innerText = dataRep.ventas_totales_dia.toFixed(2);

            // Filtrar productos con stock crítico calculados mediante las alertas del sistema
            const critItems = products.filter(p => p.alertaStock === 'roja' || p.alertaStock === 'naranja');
            document.getElementById('dashboard-stock-critico').innerText = critItems.length;

            // Cargar notificaciones lógicas en el modal
            cargarNotificacionesProlog(products);
        } catch (err) {
            console.error('Error al actualizar Dashboard:', err);
        }
    }

    function cargarNotificacionesProlog(productList) {
        const container = document.getElementById('notifications-container');
        const badge = document.getElementById('notification-badge');
        if (!container) return;

        container.innerHTML = '';
        let count = 0;

        productList.forEach(p => {
            // Notificación por stock agotado (AlertaStock: roja)
            if (p.alertaStock === 'roja') {
                count++;
                const item = document.createElement('div');
                item.className = 'px-6 py-4 hover:bg-surface-container-low flex gap-4 cursor-pointer border-b border-slate-50';
                item.innerHTML = `
                    <div class="w-10 h-10 rounded-full bg-red-100 text-red-700 flex items-center justify-center shrink-0">
                        <span class="material-symbols-outlined" style="font-variation-settings: 'FILL' 1;">error</span>
                    </div>
                    <div>
                        <span class="font-body font-semibold text-sm block">Producto Agotado</span>
                        <span class="text-xs text-red-600 block font-bold">${p.name} requiere reabastecimiento inmediato.</span>
                    </div>
                `;
                container.appendChild(item);
            }
            // Notificación por producto vencido (AlertaVencimiento: roja)
            if (p.alertaVencimiento === 'roja') {
                count++;
                const item = document.createElement('div');
                item.className = 'px-6 py-4 hover:bg-surface-container-low flex gap-4 cursor-pointer border-b border-slate-50';
                item.innerHTML = `
                    <div class="w-10 h-10 rounded-full bg-red-100 text-red-600 flex items-center justify-center shrink-0">
                        <span class="material-symbols-outlined" style="font-variation-settings: 'FILL' 1;">warning</span>
                    </div>
                    <div>
                        <span class="font-body font-semibold text-sm block">Caducidad Detectada</span>
                        <span class="text-xs text-red-600 block font-bold">${p.name} venció el ${p.dueDate}. Retirar de percha.</span>
                    </div>
                `;
                container.appendChild(item);
            }
            // Notificación por vencimiento inminente con descuento (AlertaVencimiento: naranja)
            if (p.alertaVencimiento === 'naranja') {
                count++;
                const item = document.createElement('div');
                item.className = 'px-6 py-4 hover:bg-surface-container-low flex gap-4 cursor-pointer border-b border-slate-50';
                item.innerHTML = `
                    <div class="w-10 h-10 rounded-full bg-orange-100 text-orange-700 flex items-center justify-center shrink-0">
                        <span class="material-symbols-outlined" style="font-variation-settings: 'FILL' 1;">sell</span>
                    </div>
                    <div>
                        <span class="font-body font-semibold text-sm block">Oferta de Vencimiento</span>
                        <span class="text-xs text-orange-600 block font-bold">${p.name} vence pronto. Descuento: ${p.descuentoProlog}% aplicado en caja.</span>
                    </div>
                `;
                container.appendChild(item);
            }
        });

        if (count > 0) {
            badge.classList.remove('hidden');
        } else {
            badge.classList.add('hidden');
            container.innerHTML = '<p class="text-xs text-slate-400 text-center py-8">No hay alertas lógicas en curso.</p>';
        }
    }

    // Inicializar el sistema
    init();
});
