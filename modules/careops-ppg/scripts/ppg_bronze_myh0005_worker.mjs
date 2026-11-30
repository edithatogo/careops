// SPDX-License-Identifier: Apache-2.0
// Dedicated MYH0005 entry point; state and native scope are bound independently.
import {run} from '../tools/bronze/myhospitals-worker.mjs';
await run('aihw_myh0005');
