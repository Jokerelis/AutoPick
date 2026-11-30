import { useState } from 'react';
import CompanyLogin from './components/CompanyLogin';
import CarCatalog from './components/CarCatalog';
import BookingForm from './components/BookingForm';
import AdminPanel from './components/AdminPanel';
import Reservations from './components/Reservations';
import './App.css';

function App() {
    const [session, setSession] = useState(null);
    const [cars, setCars] = useState([]);
    const [selectedCar, setSelectedCar] = useState(null);
    const [activePage, setActivePage] = useState('cars');

    async function connectCompany(username, password) {
        const response = await fetch('/api/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                username,
                password
            })
        });

        if (!response.ok) {
            throw new Error('Login failed');
        }

        const data = await response.json();

        const carsResponse = await fetch(
            `/api/companies/${data.company_id}/cars`,
            {
                headers: {
                    'Authorization': `Bearer ${data.access_token}`
                }
            }
        );

        if (!carsResponse.ok) {
            throw new Error('Failed to load cars');
        }

        setCars(await carsResponse.json());

        setSession({
            username: data.username,
            companyId: data.company_id,
            token: data.access_token,
            role: data.role
        });

        setSelectedCar(null);
        setActivePage('cars');
    }

    function disconnectCompany() {
        setSession(null);
        setCars([]);
        setSelectedCar(null);
        setActivePage('cars');
    }

    function changePage(page) {
        setActivePage(page);
        setSelectedCar(null);
    }

    return (
        <>
            <nav className="navbar navbar-dark bg-dark">
                <div className="container">
                    <span className="navbar-brand fw-bold">
                        AutoPick
                    </span>

                    <span className="text-white-50">
                        Car Rental
                    </span>
                </div>
            </nav>

            <header className="hero">
                <div className="container">
                    <h1 className="display-5 fw-bold">
                        Find your perfect car
                    </h1>

                    <p className="lead">
                        Choose a car and enjoy a simple rental experience.
                    </p>
                </div>
            </header>

            <main className="container py-5">
                {!session ? (
                    <CompanyLogin onConnect={connectCompany} />
                ) : (
                    <>
                        <div className="d-flex justify-content-between align-items-center mb-4">
                            <div>
                                <h2>
                                    {session.role === 'ADMIN'
                                        ? 'Administration'
                                        : 'AutoPick'}
                                </h2>

                                <p className="text-muted mb-0">
                                    {session.username} | {session.role}
                                </p>
                            </div>

                            <button
                                className="btn btn-outline-dark"
                                onClick={disconnectCompany}
                            >
                                Logout
                            </button>
                        </div>

                        <div className="d-flex gap-2 mb-4">
                            <button
                                className={
                                    activePage === 'cars'
                                        ? 'btn btn-dark'
                                        : 'btn btn-outline-dark'
                                }
                                onClick={() => changePage('cars')}
                            >
                                {session.role === 'ADMIN'
                                    ? 'Administration'
                                    : 'Available cars'}
                            </button>

                            <button
                                className={
                                    activePage === 'reservations'
                                        ? 'btn btn-dark'
                                        : 'btn btn-outline-dark'
                                }
                                onClick={() => changePage('reservations')}
                            >
                                {session.role === 'ADMIN'
                                    ? 'Reservations'
                                    : 'My reservations'}
                            </button>
                        </div>

                        {activePage === 'reservations' ? (
                            <Reservations session={session} />
                        ) : session.role === 'ADMIN' ? (
                            <AdminPanel
                                session={session}
                                cars={cars}
                                setCars={setCars}
                            />
                        ) : (
                            <>
                                {selectedCar && (
                                    <BookingForm
                                        key={selectedCar.id}
                                        car={selectedCar}
                                        cars={cars}
                                        session={session}
                                        onClose={() => setSelectedCar(null)}
                                    />
                                )}

                                <CarCatalog
                                    cars={cars}
                                    onSelect={setSelectedCar}
                                />
                            </>
                        )}
                    </>
                )}
            </main>

            <footer className="bg-dark text-white text-center py-4 mt-5">
                AutoPick © 2026
            </footer>
        </>
    );
}

export default App;