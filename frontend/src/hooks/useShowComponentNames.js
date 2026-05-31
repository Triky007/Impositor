/**
 * Hook para mostrar nombres de componentes en modo debug.
 */
import { useState, useEffect } from 'react';

const useShowComponentNames = () => {
  const [show, setShow] = useState(false);

  useEffect(() => {
    const stored = localStorage.getItem('showComponentNames');
    if (stored === 'true') setShow(true);
  }, []);

  return show;
};

export default useShowComponentNames;
