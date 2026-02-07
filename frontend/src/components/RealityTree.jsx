import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { GitBranch, Plus } from 'lucide-react';
import clsx from 'clsx';
import api from '../api';

const Node = ({ node, isLast }) => (
    <div className="flex flex-col items-center relative z-10">
        <motion.div
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            className={clsx(
                "w-12 h-12 rounded-full border-2 flex items-center justify-center bg-black transition-colors duration-300",
                node.completed ? "border-neon-blue shadow-[0_0_10px_#00F0FF]" : "border-gray-700 hover:border-red-500"
            )}
        >
            <div className={clsx(
                "w-3 h-3 rounded-full",
                node.completed ? "bg-neon-blue" : "bg-gray-700"
            )} />
        </motion.div>
        <div className="mt-2 text-xs md:text-sm font-retro text-gray-300 w-24 text-center absolute top-12">
            {node.title}
        </div>
        {!isLast && <div className="h-12 w-0.5 bg-gray-800" />}
    </div>
);

const PathBranch = ({ path, onBranch }) => {
    const [expanded, setExpanded] = useState(true);

    return (
        <div className="flex flex-col items-center mx-4 min-w-[200px]">
            {/* Branch Header */}
            <motion.div
                layout
                onClick={() => setExpanded(!expanded)}
                className={clsx(
                    "p-3 rounded-lg border cursor-pointer backdrop-blur-sm mb-8 w-48 text-center transition-all duration-300 relative group",
                    path.status === 'active'
                        ? "border-red-600 bg-red-900/20 shadow-[0_0_15px_rgba(231,29,54,0.3)]"
                        : "border-gray-700 bg-gray-900/40"
                )}
            >
                <div className="font-stranger text-lg text-white tracking-wider">{path.name}</div>
                <div className="text-xs font-mono text-gray-400 uppercase">{path.status}</div>

                {/* Hover Action: Fork */}
                <button
                    onClick={(e) => { e.stopPropagation(); onBranch(path.id); }}
                    className="absolute -right-3 -top-3 hidden group-hover:flex w-8 h-8 rounded-full bg-neon-blue text-black items-center justify-center hover:scale-110 transition-transform shadow-[0_0_10px_#00F0FF]"
                    title="Fork Reality"
                >
                    <GitBranch size={16} />
                </button>
            </motion.div>

            {/* Nodes Line */}
            <AnimatePresence>
                {expanded && (
                    <motion.div
                        initial={{ opacity: 0, height: 0 }}
                        animate={{ opacity: 1, height: 'auto' }}
                        exit={{ opacity: 0, height: 0 }}
                        className="flex flex-col items-center"
                    >
                        {path.nodes?.map((node, idx) => (
                            <Node key={node.id} node={node} isLast={idx === (path.nodes?.length || 0) - 1 && !path.children?.length} />
                        ))}

                        {/* Split for children */}
                        {path.children && path.children.length > 0 && (
                            <div className="relative mt-4 pt-8 border-t-2 border-dashed border-gray-700 w-full flex justify-center gap-8">
                                {/* Connector Lines */}
                                <div className="absolute top-0 left-1/2 w-0.5 h-8 bg-dashed border-l-2 border-gray-700 -ml-[1px]" />

                                {path.children.map(child => (
                                    <PathBranch key={child.id} path={child} onBranch={onBranch} />
                                ))}
                            </div>
                        )}
                    </motion.div>
                )}
            </AnimatePresence>
        </div>
    );
};

export default function RealityTree() {
    const [paths, setPaths] = useState([]);
    const [loading, setLoading] = useState(true);
    const user_id = 1; // Hardcoded for hackathon demo

    const fetchPaths = async () => {
        try {
            // Need a recursive function to structure flat paths into a tree?
            // Actually backend returns flat list. We need to build the tree.
            const res = await api.get(`/paths/?user_id=${user_id}`);

            // Simple tree builder
            const buildTree = (items) => {
                const pMap = {};
                items.forEach(p => pMap[p.id] = { ...p, children: [] });
                const roots = [];
                items.forEach(p => {
                    if (p.parent_path_id) {
                        pMap[p.parent_path_id]?.children.push(pMap[p.id]);
                    } else {
                        roots.push(pMap[p.id]);
                    }
                });
                return roots;
            };

            setPaths(buildTree(res.data));
            setLoading(false);
        } catch (err) {
            console.error("Failed to fetch paths", err);
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchPaths();
    }, []);

    const handleCreateBase = async () => {
        try {
            await api.post(`/paths/?user_id=${user_id}`, {
                name: "Base Reality: Student",
                description: "Starting point",
                parent_path_id: null
            });
            fetchPaths();
        } catch (err) {
            console.error(err);
        }
    };

    const handleBranch = async (parentId) => {
        const name = prompt("Enter name for new Reality Timeline:");
        if (!name) return;

        try {
            await api.post(`/paths/${parentId}/branch?name=${encodeURIComponent(name)}`);
            fetchPaths();
        } catch (err) {
            console.error(err);
        }
    };

    if (loading) return <div className="min-h-screen bg-stranger-black flex items-center justify-center text-red-500 font-retro animate-pulse text-2xl crt">SCANNING REALITIES...</div>;

    return (
        <div className="min-h-screen bg-stranger-black text-white p-8 overflow-x-auto crt relative">
            <div className="absolute inset-0 bg-[radial-gradient(circle_at_center,_var(--tw-gradient-stops))] from-blue-900/10 via-black to-black z-0 pointer-events-none"></div>

            <div className="max-w-[2000px] mx-auto z-10 relative">
                <header className="mb-12 flex justify-between items-center border-b border-red-900/30 pb-4">
                    <div>
                        <h2 className="text-4xl font-stranger text-red-500 text-glow animate-flicker">REALITY MAP</h2>
                        <p className="font-retro text-gray-400 mt-1 tracking-widest uppercase">Select your timeline</p>
                    </div>
                    <div className="flex gap-4">
                        {paths.length === 0 && (
                            <button onClick={handleCreateBase} className="flex items-center gap-2 px-4 py-2 bg-red-900/30 border border-red-600 text-red-500 font-retro hover:bg-red-600 hover:text-black transition-colors hover:shadow-[0_0_20px_rgba(231,29,54,0.6)]">
                                <Plus size={16} />
                                INITIATE REALITY
                            </button>
                        )}

                    </div>
                </header>

                <div className="flex justify-center min-w-max pb-20">
                    {paths.length > 0 ? (
                        paths.map(path => (
                            <PathBranch key={path.id} path={path} onBranch={handleBranch} />
                        ))
                    ) : (
                        <div className="text-gray-500 font-retro text-xl">No active timelines found. Initiate a reality to begin.</div>
                    )}
                </div>
            </div>
        </div>
    );
}

