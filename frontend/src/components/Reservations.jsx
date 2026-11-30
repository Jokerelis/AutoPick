import { useState, useEffect } from 'react';

export default function Reservations({ session }) {
    const [reservations, setReservations] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');
    const [actionError, setActionError] = useState('');

    const isAdmin = session.role === 'ADMIN';

    useEffect(() => {
        async function loadReservations() {
            setLoading(true);
            setError('');

            try {
                const url = isAdmin
                    ? `/api/companies/${session.companyId}/reservations`
                    : `/api/companies/${session.companyId}/reservations/my`;

                const response = await fetch(url, {
                    headers: {
                        'Authorization': `Bearer ${session.token}`
                    }
                });

                if (!response.ok) {
                    throw new Error('Failed to load reservations');
                }

                setReservations(await response.json());

            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        }

        loadReservations();

    }, [session, isAdmin]);

    async function deleteReservation(id) {
        if (!window.confirm('Delete this reservation?')) {
            return;
        }

        setActionError('');

        try {
            const response = await fetch(
                `/api/companies/${session.companyId}/reservations/${id}`,
                {
                    method: 'DELETE',
                    headers: {
                        'Authorization': `Bearer ${session.token}`
                    }
                }
            );

            if (!response.ok) {
                const data = await response.json();

                throw new Error(
                    data.detail || 'Failed to delete reservation'
                );
            }

            setReservations(previous =>
                previous.filter(item => item.id !== id)
            );

        } catch (err) {
            setActionError(err.message);
        }
    }

    return (
        <div className="card shadow-sm">
            <div className="card-body">
                <h4 className="mb-4">
                    {isAdmin
                        ? 'Company reservations'
                        : 'My reservations'}
                </h4>

                {loading && (
                    <p>Loading reservations...</p>
                )}

                {error && (
                    <div className="alert alert-danger">
                        {error}
                    </div>
                )}

                {actionError && (
                    <div className="alert alert-danger">
                        {actionError}
                    </div>
                )}

                {!loading && !error && reservations.length === 0 && (
                    <p className="text-muted">
                        No reservations found.
                    </p>
                )}

                {!loading && !error && reservations.length > 0 && (
                    <div className="table-responsive">
                        <table className="table align-middle">
                            <thead>
                                <tr>
                                    <th>ID</th>

                                    {isAdmin && <th>Client</th>}

                                    <th>Car</th>
                                    <th>Start date</th>
                                    <th>End date</th>
                                    <th>Total price</th>
                                    <th>Status</th>
                                    <th>Actions</th>
                                </tr>
                            </thead>

                            <tbody>
                                {reservations.map(reservation => (
                                    <tr key={reservation.id}>
                                        <td>{reservation.id}</td>

                                        {isAdmin && (
                                            <td>
                                                {reservation.username || 'Unknown'}
                                            </td>
                                        )}

                                        <td>
                                            {reservation.brand} {reservation.model}
                                        </td>

                                        <td>
                                            {reservation.start_date}
                                        </td>

                                        <td>
                                            {reservation.end_date}
                                        </td>

                                        <td>
                                            {Number(reservation.total_price).toFixed(2)} €
                                        </td>

                                        <td>
                                            <span className={
                                                reservation.status === 'Confirmed'
                                                    ? 'badge bg-success'
                                                    : 'badge bg-secondary'
                                            }>
                                                {reservation.status}
                                            </span>
                                        </td>

                                        <td>
                                            <button
                                                className="btn btn-sm btn-outline-danger"
                                                onClick={() =>
                                                    deleteReservation(reservation.id)
                                                }
                                            >
                                                Delete
                                            </button>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                )}
            </div>
        </div>
    );
}