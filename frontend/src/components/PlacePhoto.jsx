import { useState } from 'react'

// 장소 사진. 목록 카드와 상세가 같이 쓴다.
// - 사진이 없거나(firstimage가 비어 있음) 불러오지 못하면 자리 표시 아이콘을 보이고 출처는 숨긴다.
// - 사진이 보일 때만 출처 "한국관광공사"를 함께 보인다.
export default function PlacePhoto({ src, alt, height, className = '', captionClassName = 'mt-1' }) {
  // 불러오지 못한 주소를 기억해 둔다. src가 바뀌면 다시 시도한다.
  const [failedSrc, setFailedSrc] = useState('')
  const showImage = Boolean(src) && failedSrc !== src

  return (
    <>
      {showImage ? (
        <img
          src={src}
          alt={alt}
          className={`w-100 ${className}`}
          style={{ height, objectFit: 'cover' }}
          onError={() => setFailedSrc(src)}
        />
      ) : (
        <div
          className={`w-100 d-flex align-items-center justify-content-center bg-light text-secondary ${className}`}
          style={{ height }}
        >
          <i className="bi bi-image fs-1"></i>
        </div>
      )}
      {showImage && (
        <div className={`small text-muted ${captionClassName}`}>사진: 한국관광공사</div>
      )}
    </>
  )
}
