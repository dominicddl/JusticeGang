import express from 'express';

const router: express.Router = express.Router();

router.get('/', (req, res) => {
  res.json({
    status: 'healthy',
    timestamp: new Date().toISOString(),
    service: 'justice-gang-agents',
    version: '0.1.0'
  });
});

export { router as healthRoutes };
