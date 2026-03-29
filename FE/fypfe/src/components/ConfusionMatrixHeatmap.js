import React from 'react';

/**
 * ConfusionMatrixHeatmap
 * Props:
 *   labels  — string[]
 *   matrix  — number[][] (n×n)
 *   accuracy, precision, recall — numbers (0-100)
 *   totalSamples — number
 */
const ConfusionMatrixHeatmap = ({ labels, matrix, accuracy, precision, recall, totalSamples }) => {
    if (!labels || !matrix || labels.length === 0) return null;

    const n = labels.length;
    const cellSize = Math.max(50, Math.min(80, Math.floor(560 / n)));
    const labelWidth = 160;
    const headerHeight = 160;
    const svgWidth = labelWidth + n * cellSize + 40;
    const svgHeight = headerHeight + n * cellSize + 20;

    // Find max for colour scaling
    const allValues = matrix.flat();
    const maxVal = Math.max(...allValues, 1);

    // BGR: white (correct, high), blue shades (non-diagonal)
    const cellColour = (row, col, value) => {
        const ratio = value / maxVal;
        if (row === col) {
            // diagonal = correct predictions → green gradient
            const g = Math.round(120 + ratio * 135);
            const r = Math.round(20 + (1 - ratio) * 80);
            const b = Math.round(50 + (1 - ratio) * 60);
            return `rgb(${r},${g},${b})`;
        } else {
            // off-diagonal = errors → blue/red gradient
            if (value === 0) return '#f8fafc';
            const intensity = Math.max(0, Math.min(1, ratio * 3));
            const r = Math.round(239 * intensity);
            const g = Math.round(40 * (1 - intensity));
            const b = Math.round(40 * (1 - intensity));
            return `rgb(${r},${g},${b})`;
        }
    };

    const textColour = (value, maxVal) => (value / maxVal > 0.4 ? '#ffffff' : '#1e293b');

    // Truncate label for display
    const truncate = (str, n) => str.length > n ? str.slice(0, n) + '…' : str;

    return (
        <div style={{ overflowX: 'auto' }}>
            <svg width={svgWidth} height={svgHeight} style={{ fontFamily: 'Inter, sans-serif', display: 'block', margin: '0 auto' }}>
                {/* Column header labels (rotated) */}
                {labels.map((label, col) => (
                    <text
                        key={`col-${col}`}
                        x={labelWidth + col * cellSize + cellSize / 2}
                        y={headerHeight - 8}
                        transform={`rotate(-45, ${labelWidth + col * cellSize + cellSize / 2}, ${headerHeight - 8})`}
                        textAnchor="start"
                        fontSize={Math.min(11, cellSize * 0.18)}
                        fill="#475569"
                        fontWeight="500"
                    >
                        {truncate(label, 18)}
                    </text>
                ))}

                {/* Axis headers */}
                <text x={labelWidth + (n * cellSize) / 2} y={18} textAnchor="middle" fontSize={12} fill="#2563eb" fontWeight="700">
                    Predicted Label
                </text>
                <text
                    x={14}
                    y={headerHeight + (n * cellSize) / 2}
                    transform={`rotate(-90, 14, ${headerHeight + (n * cellSize) / 2})`}
                    textAnchor="middle"
                    fontSize={12}
                    fill="#2563eb"
                    fontWeight="700"
                >
                    True Label
                </text>

                {/* Rows */}
                {matrix.map((row, r) => (
                    <g key={`row-${r}`}>
                        {/* Row label */}
                        <text
                            x={labelWidth - 8}
                            y={headerHeight + r * cellSize + cellSize / 2 + 4}
                            textAnchor="end"
                            fontSize={Math.min(11, cellSize * 0.18)}
                            fill="#475569"
                            fontWeight="500"
                        >
                            {truncate(labels[r], 20)}
                        </text>

                        {/* Cells */}
                        {row.map((value, c) => {
                            const fill = cellColour(r, c, value);
                            const txtFill = textColour(value, maxVal);
                            const x = labelWidth + c * cellSize;
                            const y = headerHeight + r * cellSize;
                            return (
                                <g key={`cell-${r}-${c}`}>
                                    <rect
                                        x={x}
                                        y={y}
                                        width={cellSize - 2}
                                        height={cellSize - 2}
                                        fill={fill}
                                        rx={3}
                                        stroke="#ffffff"
                                        strokeWidth={2}
                                    />
                                    <text
                                        x={x + cellSize / 2 - 1}
                                        y={y + cellSize / 2 + 1}
                                        textAnchor="middle"
                                        dominantBaseline="middle"
                                        fontSize={Math.min(13, cellSize * 0.22)}
                                        fill={txtFill}
                                        fontWeight="700"
                                    >
                                        {value}
                                    </text>
                                </g>
                            );
                        })}
                    </g>
                ))}
            </svg>

            {/* Legend */}
            <div style={{ display: 'flex', gap: '1.5rem', justifyContent: 'center', marginTop: '1rem', fontSize: '0.8rem', color: '#64748b', flexWrap: 'wrap' }}>
                <span style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                    <span style={{ width: 16, height: 16, borderRadius: 3, background: 'rgb(20,210,80)', display: 'inline-block' }}></span>
                    Correct (Diagonal)
                </span>
                <span style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                    <span style={{ width: 16, height: 16, borderRadius: 3, background: 'rgb(239,40,40)', display: 'inline-block' }}></span>
                    Misclassified
                </span>
                <span style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                    <span style={{ width: 16, height: 16, borderRadius: 3, background: '#f8fafc', border: '1px solid #e2e8f0', display: 'inline-block' }}></span>
                    Zero
                </span>
            </div>
        </div>
    );
};

export default ConfusionMatrixHeatmap;
