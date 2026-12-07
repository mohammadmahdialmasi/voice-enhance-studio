import { useEffect, useMemo, useState } from 'react'
import {
  ArrowDownToLine,
  AudioLines,
  Check,
  ChevronDown,
  CircleHelp,
  Cloud,
  CodeXml,
  Headphones,
  Languages,
  LoaderCircle,
  LockKeyhole,
  Mic2,
  Moon,
  Music2,
  Play,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  Upload,
  Volume2,
  Waves,
  Zap,
} from 'lucide-react'
import './App.css'

type Language = 'en' | 'fa'

type Model = {
  id: string
  name: string
  repo: string
  engine: string
  license: string
  languages: string
  summary: Record<Language, string>
  available: boolean
  install_command: string
  featured: boolean
  download: {
    status: 'online' | 'offline' | 'hosted'
    size_bytes: number | null
    downloaded_bytes: number
    downloaded: boolean
    file_count: number
    error?: string
  }
}

const sampleModels: Model[] = [
  {
    id: 'inworld-voice-isolator',
    name: 'Inworld Voice Isolator',
    repo: 'inworld/voice-isolator',
    engine: 'inworld',
    license: 'Apache-2.0',
    languages: 'Multilingual',
    summary: {
      en: 'Multilingual voice isolation for noisy recordings; keeps the foreground speaker.',
      fa: 'جداسازی گفتار چندزبانه از نویز؛ صدای گوینده‌ی اصلی را حفظ می‌کند.',
    },
    available: false,
    install_command: 'pip install -e ".[inworld]"',
    featured: true,
    download: { status: 'offline', size_bytes: null, downloaded_bytes: 0, downloaded: false, file_count: 0 },
  },
  {
    id: 'resemble-enhance',
    name: 'Resemble Enhance',
    repo: 'ResembleAI/resemble-enhance',
    engine: 'resemble',
    license: 'MIT',
    languages: 'English-tagged training data',
    summary: {
      en: 'No language prompt required; the model card tags English training data.',
      fa: 'به انتخاب زبان نیاز ندارد؛ در کارت مدل، داده‌های آموزشی انگلیسی ذکر شده‌اند.',
    },
    available: false,
    install_command: 'pip install -e ".[resemble]"',
    featured: false,
    download: { status: 'offline', size_bytes: null, downloaded_bytes: 0, downloaded: false, file_count: 0 },
  },
  {
    id: 'sepformer-dns4',
    name: 'SepFormer DNS-4',
    repo: 'speechbrain/sepformer-dns4-16k-enhancement',
    engine: 'speechbrain',
    license: 'Apache-2.0',
    languages: 'en · de · ru · fr · it · es',
    summary: {
      en: 'Speech enhancement trained on the DNS-4 challenge dataset.',
      fa: 'بهبود گفتار با مدلی آموزش‌دیده روی مجموعه‌داده‌ی DNS-4.',
    },
    available: false,
    install_command: 'pip install -e ".[speechbrain]"',
    featured: false,
    download: { status: 'offline', size_bytes: null, downloaded_bytes: 0, downloaded: false, file_count: 0 },
  },
  {
    id: 'sepformer-wham',
    name: 'SepFormer WHAM!',
    repo: 'speechbrain/sepformer-wham16k-enhancement',
    engine: 'speechbrain',
    license: 'Apache-2.0',
    languages: 'English training data',
    summary: {
      en: 'A 16 kHz speech-enhancement checkpoint trained on WHAM! data.',
      fa: 'مدل بهبود گفتار ۱۶ کیلوهرتز آموزش‌دیده با داده‌های WHAM!.',
    },
    available: false,
    install_command: 'pip install -e ".[speechbrain]"',
    featured: false,
    download: { status: 'offline', size_bytes: null, downloaded_bytes: 0, downloaded: false, file_count: 0 },
  },
]

const text = {
  en: {
    eyebrow: 'YOUR PRIVATE AUDIO WORKSPACE',
    title: 'Make every word',
    titleAccent: 'sound clearer.',
    subtitle:
      'Studio-quality speech cleanup, powered by open models. No transcripts, language detection, or audio uploads to third parties by default.',
    local: 'Runs on your machine',
    language: 'Language',
    uploadTitle: 'Bring your audio to life',
    uploadHint: 'Drop WAV, MP3, FLAC, or OGG audio here, or browse your device',
    uploadLimit: 'WAV · MP3 · FLAC · OGG · Up to 32 MB',
    browse: 'Browse files',
    selectedAudio: 'YOUR AUDIO',
    replace: 'Replace',
    modelTitle: 'Choose your model',
    modelHint: 'Pick the right sound for your recording.',
    available: 'Ready',
    setup: 'Setup needed',
    featured: 'BEST FOR MULTILINGUAL',
    modelOpen: 'View model card',
    modelInstall: 'Enable model',
    enhancementTitle: 'Enhancement',
    enhancementSubtitle: 'Your audio stays on this device unless you configure a hosted endpoint.',
    run: 'Enhance audio',
    working: 'Enhancing your audio…',
    waiting: 'Choose a WAV, MP3, FLAC, or OGG file and an installed model to get started.',
    resultTitle: 'Your enhanced audio',
    resultHint: 'Listen, then download your cleaned WAV.',
    download: 'Download WAV',
    before: 'ORIGINAL',
    after: 'ENHANCED',
    privateTitle: 'Private by default',
    privateBody: 'Local models never send audio to a cloud API.',
    modelTitleCard: 'Models, your way',
    modelBody: 'Bring your own Hugging Face Inference Endpoint whenever you need more.',
    openSource: 'Open source',
    languagesTitle: 'Language aware',
    languagesBody: 'Choose multilingual models or inspect each model’s training languages.',
    backendOffline: 'Backend not running. Start the API to load models and process audio.',
    fileTypeError: 'Choose a WAV, MP3, FLAC, or OGG audio file.',
    fileSizeError: 'That file is over the 32 MB limit.',
    audioLimitError: 'Audio must be no longer than 10 minutes and no larger than 32 MB.',
    invalidAudioError: 'This file is not readable audio. Try a valid WAV, MP3, FLAC, or OGG file.',
    noModels: 'No model is installed yet. Use the setup command shown on a model card.',
    processingFailed: 'Something went wrong while enhancing the audio.',
    hfPrivacy: 'Hosted endpoints receive your audio. Only use endpoints you trust.',
    footer: 'Built for voices everywhere.',
    github: 'GitHub',
    quality: 'Speech enhancement',
    denoise: 'Noise reduction',
    allModels: 'Available models',
    modelCount: 'models',
    audioReady: 'Audio ready',
    downloadWeights: 'Download model files',
    downloaded: 'Weights downloaded',
    metadataOffline: 'Live model sizes unavailable',
    downloadProgress: 'Downloading',
    cacheLocation: 'Cache',
    inferenceDependency: 'Optional inference dependency',
  },
  fa: {
    eyebrow: 'فضای خصوصی پردازش صدای شما',
    title: 'هر کلمه را',
    titleAccent: 'شفاف‌تر بشنوید.',
    subtitle:
      'پاک‌سازی صدای گفتار با کیفیت استودیویی و مدل‌های متن‌باز. به متن‌نگاری یا تشخیص زبان نیاز نیست؛ به‌صورت پیش‌فرض صدا به سرویس ثالثی فرستاده نمی‌شود.',
    local: 'پردازش روی دستگاه شما',
    language: 'زبان',
    uploadTitle: 'صدایتان را شفاف کنید',
    uploadHint: 'فایل WAV، MP3، FLAC یا OGG را اینجا رها کنید یا از دستگاه انتخاب کنید',
    uploadLimit: 'WAV · MP3 · FLAC · OGG · حداکثر ۳۲ مگابایت',
    browse: 'انتخاب فایل',
    selectedAudio: 'فایل صوتی شما',
    replace: 'جایگزینی',
    modelTitle: 'مدل را انتخاب کنید',
    modelHint: 'مدل متناسب با صدای ضبط‌شده را انتخاب کنید.',
    available: 'آماده',
    setup: 'نیازمند راه‌اندازی',
    featured: 'پیشنهاد برای چندزبانگی',
    modelOpen: 'مشاهده‌ی صفحه‌ی مدل',
    modelInstall: 'راه‌اندازی مدل',
    enhancementTitle: 'بهبود صدا',
    enhancementSubtitle: 'صدا روی دستگاه می‌ماند؛ مگر اینکه نقطه‌ی پایانی ابری تنظیم کنید.',
    run: 'بهبود صدا',
    working: 'در حال بهبود صدا…',
    waiting: 'برای شروع، فایل WAV، MP3، FLAC یا OGG و یک مدل نصب‌شده انتخاب کنید.',
    resultTitle: 'صدای بهبودیافته',
    resultHint: 'گوش کنید و فایل WAV پاک‌سازی‌شده را دریافت کنید.',
    download: 'دریافت فایل WAV',
    before: 'نسخه‌ی اصلی',
    after: 'بهبودیافته',
    privateTitle: 'حریم خصوصی پیش‌فرض',
    privateBody: 'مدل‌های محلی صدا را به API ابری نمی‌فرستند.',
    modelTitleCard: 'مدل به انتخاب شما',
    modelBody: 'در صورت نیاز، نقطه‌ی پایانی Hugging Face خودتان را اضافه کنید.',
    openSource: 'متن‌باز',
    languagesTitle: 'توجه به زبان',
    languagesBody: 'مدل چندزبانه انتخاب کنید یا زبان‌های آموزشی هر مدل را ببینید.',
    backendOffline: 'بک‌اند اجرا نیست. برای بارگذاری مدل‌ها و پردازش صدا، API را اجرا کنید.',
    fileTypeError: 'یک فایل صوتی با فرمت WAV، MP3، FLAC یا OGG انتخاب کنید.',
    fileSizeError: 'حجم فایل از سقف ۳۲ مگابایت بیشتر است.',
    audioLimitError: 'مدت صدا نباید بیشتر از ۱۰ دقیقه و حجم آن نباید بیشتر از ۳۲ مگابایت باشد.',
    invalidAudioError: 'این فایل صوتی قابل‌خواندن نیست. یک فایل معتبر WAV، MP3، FLAC یا OGG انتخاب کنید.',
    noModels: 'هنوز مدلی نصب نشده است. دستور راه‌اندازی را روی کارت مدل ببینید.',
    processingFailed: 'هنگام بهبود صدا خطایی رخ داد.',
    hfPrivacy: 'در مدل‌های میزبانی‌شده، صدا به نقطه‌ی پایانی انتخابی ارسال می‌شود.',
    footer: 'ساخته‌شده برای همه‌ی صداها و زبان‌ها.',
    github: 'گیت‌هاب',
    quality: 'بهبود گفتار',
    denoise: 'کاهش نویز',
    allModels: 'مدل‌های موجود',
    modelCount: 'مدل',
    audioReady: 'صدا آماده است',
    downloadWeights: 'دریافت فایل‌های مدل',
    downloaded: 'فایل‌های مدل دریافت شده‌اند',
    metadataOffline: 'اندازه‌ی زنده‌ی مدل در دسترس نیست',
    downloadProgress: 'در حال دریافت',
    cacheLocation: 'حافظه‌ی پنهان',
    inferenceDependency: 'وابستگی اختیاری استنتاج',
  },
} satisfies Record<Language, Record<string, string>>

function App() {
  const [language, setLanguage] = useState<Language>(() =>
    window.localStorage.getItem('voice-enhance-language') === 'fa' ? 'fa' : 'en',
  )
  const [models, setModels] = useState(sampleModels)
  const [apiOnline, setApiOnline] = useState<boolean | null>(null)
  const [selectedModel, setSelectedModel] = useState('inworld-voice-isolator')
  const [upload, setUpload] = useState<{ file: File; url: string } | null>(null)
  const [outputUrl, setOutputUrl] = useState('')
  const [busy, setBusy] = useState(false)
  const [dragging, setDragging] = useState(false)
  const [error, setError] = useState('')
  const [duration, setDuration] = useState<number | null>(null)
  const [downloadProgress, setDownloadProgress] = useState<{ id: string; percent: number; label: string } | null>(null)
  const file = upload?.file ?? null
  const inputUrl = upload?.url ?? ''
  const t = text[language]
  const rtl = language === 'fa'
  const activeModel = useMemo(
    () => models.find((model) => model.id === selectedModel) ?? models[0],
    [models, selectedModel],
  )

  useEffect(() => {
    document.documentElement.lang = language
    document.documentElement.dir = rtl ? 'rtl' : 'ltr'
    window.localStorage.setItem('voice-enhance-language', language)
  }, [language, rtl])

  useEffect(() => {
    let active = true
    fetch('/api/models')
      .then(async (response) => {
        if (!response.ok) throw new Error('Model catalog request failed.')
        return (await response.json()) as { models: Model[] }
      })
      .then(({ models: loadedModels }) => {
        if (!active) return
        setModels(loadedModels)
        setApiOnline(true)
        const preferred = loadedModels.find((model) => model.available && model.featured)
        const firstReady = loadedModels.find((model) => model.available)
        if (preferred ?? firstReady) setSelectedModel((preferred ?? firstReady)!.id)
      })
      .catch(() => {
        if (active) setApiOnline(false)
      })
    return () => {
      active = false
    }
  }, [])

  useEffect(() => {
    if (!upload) return
    return () => URL.revokeObjectURL(upload.url)
  }, [upload])

  useEffect(() => {
    if (!outputUrl) return
    return () => URL.revokeObjectURL(outputUrl)
  }, [outputUrl])

  function chooseFile(nextFile?: File) {
    setError('')
    setOutputUrl('')
    setDuration(null)
    setUpload(null)
    if (!nextFile) return
    if (!/\.(wav|mp3|flac|ogg)$/i.test(nextFile.name)) {
      setError(t.fileTypeError)
      return
    }
    if (nextFile.size > 32 * 1024 * 1024) {
      setError(t.fileSizeError)
      return
    }
    setUpload({ file: nextFile, url: URL.createObjectURL(nextFile) })
  }

  function formatBytes(bytes: number | null) {
    if (bytes === null) return '--'
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
    if (bytes < 1024 * 1024 * 1024) return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
    return `${(bytes / (1024 * 1024 * 1024)).toFixed(2)} GB`
  }

  async function downloadModel(model: Model) {
    if (downloadProgress?.id === model.id) return
    setError('')
    setDownloadProgress({ id: model.id, percent: 0, label: t.downloadProgress })
    try {
      const response = await fetch(`/api/models/${encodeURIComponent(model.id)}/download`, { method: 'POST' })
      if (!response.ok || !response.body) {
        throw new Error('Model download could not start.')
      }
      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''
      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() ?? ''
        for (const line of lines) {
          if (!line) continue
          const event = JSON.parse(line) as {
            event: string
            downloaded?: number
            total?: number
            cache_downloaded?: number
            error?: string
          }
          if (event.event === 'error') throw new Error(event.error ?? 'Model download failed.')
          if (event.event === 'progress' || event.event === 'file') {
            const bytes = (event.cache_downloaded ?? 0) + (event.downloaded ?? 0)
            const percent = event.total ? Math.min(100, Math.round((bytes / event.total) * 100)) : 0
            setDownloadProgress({ id: model.id, percent, label: t.downloadProgress })
          }
          if (event.event === 'complete') {
            setModels((current) => current.map((item) => item.id === model.id
              ? { ...item, download: { ...item.download, downloaded: true, status: 'online' } }
              : item))
          }
        }
      }
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Model download failed.')
    } finally {
      setDownloadProgress((current) => current?.id === model.id ? null : current)
    }
  }

  async function enhanceAudio() {
    if (!file || !activeModel?.available) return
    setBusy(true)
    setError('')
    setOutputUrl('')
    const form = new FormData()
    form.set('audio', file)
    form.set('model_id', activeModel.id)
    try {
      const response = await fetch('/api/enhance', { method: 'POST', body: form })
      if (!response.ok) {
        const body = (await response.json().catch(() => ({}))) as { detail?: string }
        const message = response.status === 415
          ? t.fileTypeError
          : response.status === 413
            ? t.audioLimitError
            : response.status === 400
              ? t.invalidAudioError
              : body.detail ?? t.processingFailed
        throw new Error(message)
      }
      const result = await response.blob()
      setOutputUrl(URL.createObjectURL(result))
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : t.processingFailed)
    } finally {
      setBusy(false)
    }
  }

  function formatTime(seconds: number | null) {
    if (seconds === null || !Number.isFinite(seconds)) return '--:--'
    return `${Math.floor(seconds / 60)
      .toString()
      .padStart(2, '0')}:${Math.floor(seconds % 60)
      .toString()
      .padStart(2, '0')}`
  }

  return (
    <div className={`app-shell${rtl ? ' rtl' : ''}`}>
      <header className="topbar">
        <a className="brand" href="#" aria-label="Voice Enhance Studio">
          <span className="brand-mark"><Waves size={21} strokeWidth={2.2} /></span>
          <span>voice<span className="brand-dot">.</span>studio</span>
        </a>
        <div className="topbar-actions">
          <div className={`connection-pill ${apiOnline ? 'online' : ''}`}>
            <span className="connection-dot" />
            {apiOnline ? t.local : t.openSource}
          </div>
          <button
            className="language-toggle"
            type="button"
            onClick={() => setLanguage(rtl ? 'en' : 'fa')}
            aria-label={t.language}
          >
            <Languages size={16} />
            {rtl ? 'EN' : 'فا'}
            <ChevronDown size={13} />
          </button>
        </div>
      </header>

      <main>
        <section className="hero">
          <div className="hero-copy">
            <div className="eyebrow"><Sparkles size={14} /> {t.eyebrow}</div>
            <h1>{t.title}<br /><span>{t.titleAccent}</span></h1>
            <p>{t.subtitle}</p>
            <div className="hero-badges">
              <span><ShieldCheck size={15} /> {t.local}</span>
              <span><Zap size={14} /> {t.quality}</span>
              <span><Languages size={15} /> {t.languagesTitle}</span>
            </div>
          </div>
          <div className="hero-art" aria-hidden="true">
            <div className="hero-orbit orbit-one" />
            <div className="hero-orbit orbit-two" />
            <div className="hero-sound-card">
              <div className="sound-card-top"><span><AudioLines size={17} /> WAVEFORM</span><span className="sound-card-dot" /></div>
              <div className="hero-wave">
                {Array.from({ length: 44 }, (_, index) => (
                  <i key={index} style={{ height: `${18 + Math.abs(Math.sin(index * 0.63) * Math.cos(index * 0.22)) * 70}%` }} />
                ))}
              </div>
              <div className="sound-card-bottom"><span>VOICE INPUT</span><span>44.1 kHz</span></div>
            </div>
            <div className="hero-float float-mic"><Mic2 size={19} /></div>
            <div className="hero-float float-spark"><Sparkles size={18} /></div>
            <div className="hero-note">clearer, not different.</div>
          </div>
        </section>

        <section className="studio">
          <div className="studio-heading">
            <div>
              <div className="section-kicker">01 / STUDIO</div>
              <h2>{t.uploadTitle}</h2>
            </div>
            <div className="studio-step"><span>01</span><i /><span>02</span><i /><span>03</span></div>
          </div>

          <div className="studio-grid">
            <div className="workspace-column">
              <div
                className={`upload-zone${dragging ? ' dragging' : ''}${file ? ' has-file' : ''}`}
                onDragOver={(event) => { event.preventDefault(); setDragging(true) }}
                onDragLeave={() => setDragging(false)}
                onDrop={(event) => {
                  event.preventDefault()
                  setDragging(false)
                  chooseFile(event.dataTransfer.files[0])
                }}
              >
                <input
                  id="audio-upload"
                  type="file"
                  accept=".wav,.mp3,.flac,.ogg,audio/wav,audio/mpeg,audio/flac,audio/ogg"
                  onChange={(event) => chooseFile(event.currentTarget.files?.[0])}
                />
                <div className="upload-icon"><Upload size={23} /></div>
                <div className="upload-copy">
                  <strong>{file ? t.audioReady : t.uploadHint}</strong>
                  <span>{file ? `${file.name} · ${(file.size / (1024 * 1024)).toFixed(1)} MB` : t.uploadLimit}</span>
                </div>
                <label
                  htmlFor="audio-upload"
                  className="browse-button"
                  tabIndex={0}
                  role="button"
                  onKeyDown={(event) => {
                    if (event.key === 'Enter' || event.key === ' ') {
                      event.preventDefault()
                      document.getElementById('audio-upload')?.click()
                    }
                  }}
                >
                  {file ? <RefreshCw size={15} /> : <Upload size={15} />}
                  {file ? t.replace : t.browse}
                </label>
              </div>

              {file && inputUrl && (
                <div className="audio-card">
                  <div className="audio-card-heading">
                    <span className="audio-card-icon"><Music2 size={16} /></span>
                    <div><small>{t.selectedAudio}</small><strong>{file.name}</strong></div>
                    <span className="audio-duration">{formatTime(duration)}</span>
                  </div>
                  <audio
                    controls
                    src={inputUrl}
                    onLoadedMetadata={(event) => setDuration(event.currentTarget.duration)}
                  />
                </div>
              )}

              <div className="models-heading">
                <div>
                  <div className="section-kicker">02 / MODEL</div>
                  <h2>{t.modelTitle}</h2>
                  <p>{t.modelHint}</p>
                </div>
                <span className="model-total">{models.length} {t.modelCount}</span>
              </div>

              <div className="model-list">
                {models.map((model, index) => {
                  const selected = model.id === selectedModel
                  return (
                    <button
                      className={`model-card${selected ? ' selected' : ''}${!model.available ? ' unavailable' : ''}`}
                      key={model.id}
                      type="button"
                      onClick={() => { setSelectedModel(model.id); setError('') }}
                      aria-pressed={selected}
                    >
                      <span className={`model-symbol symbol-${index % 4}`}>
                        {index === 0 ? <Headphones size={19} /> : index === 1 ? <Sparkles size={18} /> : <AudioLines size={19} />}
                      </span>
                      <span className="model-details">
                        <span className="model-name-row">
                          <strong>{model.name}</strong>
                          {model.featured && <em>{t.featured}</em>}
                        </span>
                        <span className="model-summary">{model.summary[language] ?? model.summary.en}</span>
                        <span className="model-tags"><i>{model.languages}</i><i>{model.license}</i></span>
                          {model.download.status !== 'hosted' && (
                            <span className="model-download-state">
                              {model.download.downloaded
                                ? t.downloaded
                                : model.download.status === 'offline'
                                  ? t.metadataOffline
                                  : `${formatBytes(model.download.size_bytes)} · ${model.download.file_count} files`}
                              {downloadProgress?.id === model.id && ` · ${downloadProgress.percent}%`}
                            </span>
                          )}
                      </span>
                      <span className={`model-status ${model.available ? 'ready' : ''}`}>
                        {model.available ? <Check size={13} /> : <LockKeyhole size={12} />}
                        {model.available ? t.available : t.setup}
                      </span>
                    </button>
                  )
                })}
              </div>

              {activeModel && activeModel.download.status !== 'hosted' && (
                <div className="model-download-note">
                  <div>
                    <strong>{activeModel.download.downloaded ? t.downloaded : t.downloadWeights}</strong>
                    <small>{t.inferenceDependency}: {activeModel.install_command}</small>
                    {activeModel.download.status === 'offline' && <small>{t.metadataOffline}</small>}
                  </div>
                  <button
                    type="button"
                    disabled={activeModel.download.downloaded || downloadProgress?.id === activeModel.id}
                    onClick={() => void downloadModel(activeModel)}
                  >
                    {downloadProgress?.id === activeModel.id
                      ? <LoaderCircle className="spin" size={14} />
                      : activeModel.download.downloaded
                        ? <Check size={14} />
                        : <ArrowDownToLine size={14} />}
                    {activeModel.download.downloaded ? t.downloaded : t.downloadWeights}
                  </button>
                </div>
              )}

              {activeModel && !activeModel.available && (
                <div className="install-note">
                  <CircleHelp size={17} />
                  <div><strong>{t.modelInstall}: {activeModel.name}</strong><code>{activeModel.install_command}</code></div>
                  <a href={`https://huggingface.co/${activeModel.repo}`} target="_blank" rel="noreferrer" aria-label={t.modelOpen}>
                    <ArrowDownToLine size={16} />
                  </a>
                </div>
              )}
            </div>

            <aside className="process-panel">
              <div className="panel-title">
                <span className="panel-icon"><Waves size={17} /></span>
                <div><h3>{t.enhancementTitle}</h3><span>{t.enhancementSubtitle}</span></div>
              </div>
              {activeModel && (
                <div className="selected-model">
                  <span className="selected-model-label">{t.modelTitle}</span>
                  <div><strong>{activeModel.name}</strong><a href={`https://huggingface.co/${activeModel.repo}`} target="_blank" rel="noreferrer">{t.modelOpen} ↗</a></div>
                </div>
              )}
              <div className="processing-steps">
                <div className="process-step complete"><span><Check size={13} /></span><div><strong>{t.uploadTitle}</strong><small>{file ? t.audioReady : t.uploadLimit}</small></div></div>
                <div className="step-connector" />
                <div className={`process-step${activeModel?.available ? ' complete' : ''}`}><span>{activeModel?.available ? <Check size={13} /> : '2'}</span><div><strong>{t.modelTitle}</strong><small>{activeModel?.name ?? t.noModels}</small></div></div>
                <div className="step-connector" />
                <div className={`process-step${outputUrl ? ' complete' : ''}`}><span>{outputUrl ? <Check size={13} /> : '3'}</span><div><strong>{t.resultTitle}</strong><small>{outputUrl ? t.after : t.waiting}</small></div></div>
              </div>
              <div className="panel-privacy">
                {activeModel?.engine === 'hf-endpoint' ? <Cloud size={16} /> : <LockKeyhole size={16} />}
                <span>{activeModel?.engine === 'hf-endpoint' ? t.hfPrivacy : t.privateBody}</span>
              </div>
              <button
                className="enhance-button"
                type="button"
                onClick={enhanceAudio}
                disabled={!file || !activeModel?.available || busy}
              >
                {busy ? <LoaderCircle className="spin" size={18} /> : <Sparkles size={18} />}
                {busy ? t.working : t.run}
                {!busy && <span className="button-arrow">↗</span>}
              </button>
              <p className="panel-footnote"><ShieldCheck size={13} /> {t.local}</p>
            </aside>
          </div>

          {error && <div className="error-message" role="alert">{error}</div>}
          {apiOnline === false && <div className="offline-message"><CircleHelp size={16} /> {t.backendOffline}</div>}
          {apiOnline && models.length === 0 && <div className="offline-message">{t.noModels}</div>}

          {outputUrl && (
            <section className="result-card" aria-live="polite">
              <div className="result-heading">
                <div className="result-icon"><Volume2 size={20} /></div>
                <div><div className="section-kicker">03 / RESULT</div><h2>{t.resultTitle}</h2><p>{t.resultHint}</p></div>
                <a className="download-button" href={outputUrl} download="enhanced.wav"><ArrowDownToLine size={17} />{t.download}</a>
              </div>
              <div className="result-audio">
                <div className="result-label"><span>{t.after}</span><span>{activeModel?.name}</span></div>
                <audio controls src={outputUrl} />
              </div>
            </section>
          )}
        </section>

        <section className="trust-strip">
          <div><span className="trust-icon"><LockKeyhole size={17} /></span><div><strong>{t.privateTitle}</strong><p>{t.privateBody}</p></div></div>
          <div><span className="trust-icon"><Sparkles size={17} /></span><div><strong>{t.modelTitleCard}</strong><p>{t.modelBody}</p></div></div>
          <div><span className="trust-icon"><Languages size={17} /></span><div><strong>{t.languagesTitle}</strong><p>{t.languagesBody}</p></div></div>
        </section>
      </main>

      <footer className="footer">
        <a className="brand footer-brand" href="#"><span className="brand-mark"><Waves size={18} /></span><span>voice<span className="brand-dot">.</span>studio</span></a>
        <span>{t.footer}</span>
        <a className="footer-link" href="https://github.com/mohammadmahdialmasi/voice-enhance-studio" target="_blank" rel="noreferrer"><CodeXml size={16} /> {t.github}</a>
      </footer>
      <div className="ambient ambient-left" aria-hidden="true" />
      <div className="ambient ambient-right" aria-hidden="true" />
      <div className="floating-audio" aria-hidden="true"><Play size={13} fill="currentColor" /></div>
      <div className="floating-moon" aria-hidden="true"><Moon size={16} /></div>
      <div className="floating-note" aria-hidden="true"><Volume2 size={16} /></div>
    </div>
  )
}

export default App
