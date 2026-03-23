import { Link } from "react-router-dom";

function HomePage() {
  return (
    <div className="container center">
      <h1>Welcome Techy, Let&apos;s Start Predicting</h1>

      <div className="card-container">
        <Link to="/failure" className="card">
          <h2>Predict Failure</h2>
          <p>Check if a failure is likely to occur.</p>
        </Link>

        <Link to="/type" className="card">
          <h2>Predict Failure Type</h2>
          <p>Identify what kind of failure may happen.</p>
        </Link>
      </div>
    </div>
  );
}

export default HomePage;
