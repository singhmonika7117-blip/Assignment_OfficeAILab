# OrderIQ — Colorful Frontend Edition

This is a redesigned React/Vite frontend for the Exercise Assignment project.

## Design changes
- Colorful purple/pink gradient visual style
- Modern rounded cards and icons
- Responsive sidebar/navigation
- KPI cards for orders, revenue, delayed orders and on-time rate
- Revenue line chart
- Delivery performance donut chart
- Category revenue bar chart
- Search box for categories
- API connected / demo-data indicator
- Dark mode
- Mobile-friendly layout

## Run

```bash
npm install
npm run dev
```

Open:

http://localhost:5173

The frontend expects the Python backend at:

http://localhost:8000

It uses:

GET /analytics/summary

If the backend is unavailable, the UI automatically displays the sample dashboard data used by the existing project.

## Important
This folder is intended as a drop-in replacement for the `frontend` folder of the original Exercise_Assignment_Project. Keep the existing Python `backend` folder unchanged when combining the two.
