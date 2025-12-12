// Simple JSON Lines log viewer with live tail for steps.log
// Usage: node log_viewer.js [pathToStepsLog]

const fs = require('fs');
const path = require('path');

const stepsLogPath = process.argv[2] || path.join(__dirname, 'logs', 'steps.log');

function printLine(line) {
	if (!line || !line.trim()) return;
	try {
		const obj = JSON.parse(line);
		if (obj.event === 'step') {
			const s = obj.payload;
			console.log(`[${s.timestamp}] [${obj.sessionId}] step=${s.step} status=${s.status} - ${s.deskripsi}`);
			if (s.error_detail) console.log(`  error: ${s.error_detail}`);
			if (s.data_sample) console.log(`  data: ${s.data_sample}`);
		} else if (obj.event === 'finalize') {
			console.log(`[${obj.payload.timestamp}] [${obj.sessionId}] === session finalized: ${obj.payload.status} ===`);
		} else {
			console.log(line);
		}
	} catch (e) {
		console.log(line);
	}
}

function tailFile(filePath) {
	console.log(`Following ${filePath} ...`);

	fs.mkdirSync(path.dirname(filePath), { recursive: true });
	fs.closeSync(fs.openSync(filePath, 'a'));

	const stream = fs.createReadStream(filePath, { encoding: 'utf8', flags: 'r', start: 0 });
	let leftover = '';

	stream.on('data', chunk => {
		const data = leftover + chunk;
		const lines = data.split(/\r?\n/);
		leftover = lines.pop() || '';
		for (const l of lines) printLine(l);
	});

	stream.on('end', () => {
		// Switch to fs.watch for live appends
		let fileSize = fs.statSync(filePath).size;
		fs.watch(filePath, (eventType) => {
			if (eventType !== 'change') return;
			const stats = fs.statSync(filePath);
			if (stats.size < fileSize) {
				// rotated/truncated
				fileSize = 0;
			}
			const readStream = fs.createReadStream(filePath, { encoding: 'utf8', start: fileSize });
			let pending = '';
			readStream.on('data', chunk => {
				const data = pending + chunk;
				const lines = data.split(/\r?\n/);
				pending = lines.pop() || '';
				for (const l of lines) printLine(l);
			});
			readStream.on('end', () => {
				fileSize = stats.size;
			});
		});
	});
}

tailFile(stepsLogPath);


