import { useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { FiUploadCloud } from 'react-icons/fi'

function UploadSection({ onUpload, isUploading }) {
  const onDrop = useCallback(
    async (acceptedFiles) => {
      if (!acceptedFiles?.length) return
      await onUpload(acceptedFiles[0])
    },
    [onUpload],
  )

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    multiple: false,
    accept: { 'video/*': [] },
  })

  return (
    <section
      {...getRootProps()}
      className={`glass-panel min-h-32 cursor-pointer border border-dashed p-5 transition ${
        isDragActive ? 'border-cyan-400 bg-cyan-500/10' : 'border-slate-600/70'
      }`}
    >
      <input {...getInputProps()} />
      <div className="flex items-center gap-3">
        <FiUploadCloud className="text-2xl text-cyan-300" />
        <div>
          <p className="text-sm font-medium text-slate-100">
            {isUploading ? 'Analyzing video...' : 'Drag and drop a video file or click to upload'}
          </p>
          <p className="text-xs text-slate-400">
            MP4, MOV, or WebM supported. AI processing is simulated for now.
          </p>
        </div>
      </div>

      {isUploading && (
        <div className="mt-4 h-1.5 w-full overflow-hidden rounded-full bg-slate-800">
          <div className="h-full w-1/3 animate-loading-bar rounded-full bg-cyan-400" />
        </div>
      )}
    </section>
  )
}

export default UploadSection
