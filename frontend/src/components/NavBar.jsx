import { Link, NavLink } from 'react-router'

// 상단 메뉴. 모든 화면 위에 보인다. 하위 경로(/places/123, /trips/5)에서도 해당 메뉴가 강조된다.
export default function NavBar() {
  return (
    <nav className="navbar navbar-expand bg-body-tertiary border-bottom">
      <div className="container">
        <Link to="/" className="navbar-brand">
          경주 여행 도우미
        </Link>
        <div className="navbar-nav">
          <NavLink to="/places" className="nav-link">
            장소
          </NavLink>
          <NavLink to="/trips" className="nav-link">
            일정
          </NavLink>
          <NavLink to="/chat" className="nav-link">
            채팅
          </NavLink>          
          <NavLink to="/plan" className="nav-link">
            AI플랜
          </NavLink>            
        </div>
      </div>
    </nav>
  )
}
