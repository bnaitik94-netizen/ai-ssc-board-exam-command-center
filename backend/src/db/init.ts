import dotenv from 'dotenv';
import path from 'path';
import { seedDatabase } from './seed';
import { DB_PATH } from './database';

dotenv.config({ path: path.resolve(__dirname, '../../../.env') });

async function run() {
  console.log('Initializing SQLite Database at:', DB_PATH);
  await seedDatabase();
  console.log('Database seeded with semiClass8, semiClass9, and semiClass10 syllabus.');
}

run().catch((err) => {
  console.error('Database initialization failed:', err);
  process.exit(1);
});
