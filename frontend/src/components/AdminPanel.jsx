import { useState, useEffect } from 'react';

const emptyCar = {
    brand: '',
    model: '',
    category: 'Economic',
    body_type: 'Hatchback',
    is_4x4: false,
    base_price: '',
    status: 'Available'
};

export default function AdminPanel({ session, cars, setCars }) {
    const [car, setCar] = useState({ ...emptyCar });
    const [editingId, setEditingId] = useState(null);
    const [surcharge, setSurcharge] = useState('');
    const [message, setMessage] = useState('');
    const [error, setError] = useState('');

    const api = `/api/companies/${session.companyId}`;

    async function request(path, method = 'GET', data) {
        const response = await fetch(`${api}${path}`, {
            method,
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${session.token}`
            },
            body: data === undefined
                ? undefined
                : JSON.stringify(data)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                typeof result.detail === 'string'
                    ? result.detail
                    : 'Request failed'
            );
        }

        return result;
    }

    useEffect(() => {
        async function loadSettings() {
            try {
                const data = await request('/settings');

                setSurcharge(
                    Math.round(data.weekend_surcharge * 10000) / 100
                );
            } catch (err) {
                setError(err.message);
            }
        }

        loadSettings();
    }, []);

    function changeField(e) {
        const { name, value, checked, type } = e.target;

        setCar(previous => ({
            ...previous,
            [name]: type === 'checkbox' ? checked : value
        }));
    }

    function resetForm() {
        setCar({ ...emptyCar });
        setEditingId(null);
    }

    function editCar(selectedCar) {
        setCar({
            brand: selectedCar.brand,
            model: selectedCar.model,
            category: selectedCar.category,
            body_type: selectedCar.body_type,
            is_4x4: selectedCar.is_4x4,
            base_price: selectedCar.base_price,
            status: selectedCar.status
        });

        setEditingId(selectedCar.id);
        setMessage('');
        setError('');
    }

    async function saveCar(e) {
        e.preventDefault();
        setError('');
        setMessage('');

        try {
            const data = {
                ...car,
                base_price: Number(car.base_price)
            };

            if (editingId !== null) {
                const updated = await request(
                    `/cars/${editingId}`, 'PUT', data
                );

                setCars(previous => previous.map(
                    item => item.id === editingId
                        ? updated
                        : item
                ));

                setMessage('Car updated successfully');
            } else {
                const created = await request(
                    '/cars', 'POST', data
                );

                setCars(previous => [...previous, created]);
                setMessage('Car added successfully');
            }

            resetForm();

        } catch (err) {
            setError(err.message);
        }
    }

    async function deleteCar(id) {
        if (!window.confirm('Delete this car?')) {
            return;
        }

        setError('');
        setMessage('');

        try {
            await request(`/cars/${id}`, 'DELETE');

            setCars(previous => previous.filter(
                item => item.id !== id
            ));

            if (editingId === id) {
                resetForm();
            }

            setMessage('Car deleted successfully');

        } catch (err) {
            setError(err.message);
        }
    }

    async function saveSettings(e) {
        e.preventDefault();
        setError('');
        setMessage('');

        try {
            const data = await request('/settings', 'PUT', {
                weekend_surcharge: Number(surcharge) / 100
            });

            setSurcharge(
                Math.round(data.weekend_surcharge * 10000) / 100
            );

            setMessage('Settings updated successfully');

        } catch (err) {
            setError(err.message);
        }
    }

    return (
        <div>
            {message && (
                <div className="alert alert-success">
                    {message}
                </div>
            )}

            {error && (
                <div className="alert alert-danger">
                    {error}
                </div>
            )}

            <div className="card shadow-sm mb-4">
                <div className="card-body">
                    <h4>Company settings</h4>

                    <form onSubmit={saveSettings}>
                        <label className="form-label">
                            Weekend surcharge (%)
                        </label>

                        <input
                            type="number"
                            className="form-control mb-3"
                            min="0"
                            max="100"
                            step="0.01"
                            required
                            value={surcharge}
                            onChange={e =>
                                setSurcharge(e.target.value)
                            }
                        />

                        <button className="btn btn-dark">
                            Save settings
                        </button>
                    </form>
                </div>
            </div>

            <div className="card shadow-sm mb-4">
                <div className="card-body">
                    <h4>
                        {editingId !== null
                            ? 'Edit car'
                            : 'Add car'}
                    </h4>

                    <form onSubmit={saveCar}>
                        <div className="row g-3">

                            <div className="col-md-6">
                                <label className="form-label">
                                    Brand
                                </label>
                                <input
                                    className="form-control"
                                    name="brand"
                                    value={car.brand}
                                    onChange={changeField}
                                    required
                                />
                            </div>

                            <div className="col-md-6">
                                <label className="form-label">
                                    Model
                                </label>
                                <input
                                    className="form-control"
                                    name="model"
                                    value={car.model}
                                    onChange={changeField}
                                    required
                                />
                            </div>

                            <div className="col-md-6">
                                <label className="form-label">
                                    Category
                                </label>
                                <select
                                    className="form-select"
                                    name="category"
                                    value={car.category}
                                    onChange={changeField}
                                >
                                    <option>Economic</option>
                                    <option>Comfort</option>
                                    <option>Sport</option>
                                    <option>Premium</option>
                                </select>
                            </div>

                            <div className="col-md-6">
                                <label className="form-label">
                                    Body type
                                </label>
                                <select
                                    className="form-select"
                                    name="body_type"
                                    value={car.body_type}
                                    onChange={changeField}
                                >
                                    <option>Hatchback</option>
                                    <option>Sedan</option>
                                    <option>SUV</option>
                                    <option>Coupe</option>
                                    <option>Convertible</option>
                                    <option>Wagon</option>
                                </select>
                            </div>

                            <div className="col-md-6">
                                <label className="form-label">
                                    Base price (€)
                                </label>
                                <input
                                    type="number"
                                    className="form-control"
                                    name="base_price"
                                    min="0.01"
                                    step="0.01"
                                    value={car.base_price}
                                    onChange={changeField}
                                    required
                                />
                            </div>

                            <div className="col-md-6">
                                <label className="form-label">
                                    Status
                                </label>
                                <select
                                    className="form-select"
                                    name="status"
                                    value={car.status}
                                    onChange={changeField}
                                >
                                    <option>Available</option>
                                    <option>Unavailable</option>
                                </select>
                            </div>

                            <div className="col-12">
                                <div className="form-check">
                                    <input
                                        type="checkbox"
                                        className="form-check-input"
                                        name="is_4x4"
                                        id="is_4x4"
                                        checked={car.is_4x4}
                                        onChange={changeField}
                                    />
                                    <label
                                        className="form-check-label"
                                        htmlFor="is_4x4"
                                    >
                                        4x4
                                    </label>
                                </div>
                            </div>

                        </div>

                        <button className="btn btn-dark mt-3">
                            {editingId !== null
                                ? 'Save changes'
                                : 'Add car'}
                        </button>

                        {editingId !== null && (
                            <button
                                type="button"
                                className="btn btn-secondary mt-3 ms-2"
                                onClick={resetForm}
                            >
                                Cancel
                            </button>
                        )}
                    </form>
                </div>
            </div>

            <div className="card shadow-sm">
                <div className="card-body">
                    <h4>Company cars</h4>

                    <div className="table-responsive">
                        <table className="table align-middle">
                            <thead>
                                <tr>
                                    <th>ID</th>
                                    <th>Car</th>
                                    <th>Category</th>
                                    <th>Price/day</th>
                                    <th>Status</th>
                                    <th>Actions</th>
                                </tr>
                            </thead>

                            <tbody>
                                {cars.map(item => (
                                    <tr key={item.id}>
                                        <td>{item.id}</td>
                                        <td>
                                            {item.brand} {item.model}
                                        </td>
                                        <td>{item.category}</td>
                                        <td>{item.base_price} €</td>
                                        <td>{item.status}</td>
                                        <td>
                                            <button
                                                className="btn btn-sm btn-outline-dark me-2"
                                                onClick={() => editCar(item)}
                                            >
                                                Edit
                                            </button>

                                            <button
                                                className="btn btn-sm btn-outline-danger"
                                                onClick={() => deleteCar(item.id)}
                                            >
                                                Delete
                                            </button>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </div>
    );
}