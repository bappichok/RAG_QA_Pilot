import { useState, useRef } from 'react';
import { X, Upload, File as FileIcon, Loader2 } from 'lucide-react';
import { uploadDocument } from '../api/client';

interface UploadModalProps {
  onClose: () => void;
  onSuccess: () => void;
}

export default function UploadModal({ onClose, onSuccess }: UploadModalProps) {
  const [file, setFile] = useState<File | null>(null);
  const [collection, setCollection] = useState('pdfs');
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setError(null);
    }
  };

  const handleUpload = async () => {
    if (!file) return;
    setIsUploading(true);
    setError(null);

    try {
      const result = await uploadDocument(file, collection);
      if (result.error) {
        setError(result.error as string);
      } else {
        onSuccess();
        onClose();
      }
    } catch (err: any) {
      setError(err.message || 'Upload failed');
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-gray-900/50 backdrop-blur-sm z-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-xl shadow-xl w-full max-w-md border border-gray-200 overflow-hidden">
        <div className="flex items-center justify-between p-4 border-b border-gray-100">
          <h2 className="text-lg font-bold text-gray-800">Upload Document</h2>
          <button onClick={onClose} className="p-1 hover:bg-gray-100 rounded text-gray-500 transition-colors">
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="p-4 space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Target Collection</label>
            <select
              value={collection}
              onChange={(e) => setCollection(e.target.value)}
              className="w-full border border-gray-300 rounded-lg p-2 text-sm text-gray-800 bg-white focus:ring-2 focus:ring-emerald-500 outline-none"
            >
              <option value="pdfs">PDF Documentation</option>
              <option value="selenium">Selenium Java Code</option>
              <option value="playwright">Playwright TS Code</option>
              <option value="testcases">Test Cases (.xlsx)</option>
              <option value="jira">JIRA Bugs (.xlsx)</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">File</label>
            <div
              className={`border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition-colors ${
                file ? 'border-emerald-400 bg-emerald-50' : 'border-gray-300 hover:border-gray-400 bg-gray-50'
              }`}
              onClick={() => fileInputRef.current?.click()}
            >
              <input type="file" className="hidden" ref={fileInputRef} onChange={handleFileSelect} />
              {file ? (
                <div className="flex items-center justify-center gap-2 text-emerald-700">
                  <FileIcon className="w-5 h-5" />
                  <span className="text-sm font-medium truncate max-w-[200px]">{file.name}</span>
                </div>
              ) : (
                <div className="flex flex-col items-center justify-center text-gray-500">
                  <Upload className="w-6 h-6 mb-2 text-gray-400" />
                  <span className="text-sm">Click to select a file</span>
                  <span className="text-xs text-gray-400 mt-1">PDF, Java, TS, or Excel</span>
                </div>
              )}
            </div>
          </div>

          {error && <div className="p-2 bg-red-50 text-red-600 text-sm rounded border border-red-100">{error}</div>}
        </div>

        <div className="p-4 border-t border-gray-100 flex justify-end gap-2 bg-gray-50">
          <button
            onClick={onClose}
            className="px-4 py-2 text-sm font-medium text-gray-600 hover:text-gray-800 transition-colors"
            disabled={isUploading}
          >
            Cancel
          </button>
          <button
            onClick={handleUpload}
            disabled={!file || isUploading}
            className="px-4 py-2 bg-emerald-500 hover:bg-emerald-600 text-white text-sm font-medium rounded-lg shadow-sm disabled:opacity-50 flex items-center gap-2 transition-colors"
          >
            {isUploading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Upload className="w-4 h-4" />}
            {isUploading ? 'Uploading & Ingesting...' : 'Upload'}
          </button>
        </div>
      </div>
    </div>
  );
}
