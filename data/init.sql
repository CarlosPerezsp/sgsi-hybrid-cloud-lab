-- Solo para una base desechable nueva. Datos ficticios; no ejecutar sobre el original.
CREATE TABLE public.calificaciones (
  estudiante text NOT NULL,
  curso text NOT NULL,
  nota integer NOT NULL CHECK (nota BETWEEN 0 AND 100),
  PRIMARY KEY (estudiante, curso)
);
INSERT INTO public.calificaciones (estudiante, curso, nota) VALUES
 ('DEMO-001','Redes',91),
 ('DEMO-002','Bases de datos',86),
 ('DEMO-003','Seguridad',94);
