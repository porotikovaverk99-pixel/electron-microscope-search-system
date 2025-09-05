// src/NewReport/generateDocx.js
import { saveAs } from 'file-saver';
import { Document, Packer, Paragraph, TextRun, ImageRun, AlignmentType } from 'docx';

/**
 * Загружает изображение по пути
 * @param {string} path - путь к изображению
 * @returns {Promise<ArrayBuffer|null>}
 */
async function getImageData(path) {
  try {
    const response = await fetch(`http://127.0.0.1:5000/api/image?path=${encodeURIComponent(path)}`);
    if (!response.ok) throw new Error('Image not found');
    return await response.arrayBuffer();
  } catch (err) {
    console.error('Ошибка загрузки изображения:', err);
    return null;
  }
}

/**
 * Создаёт стилизованный TextRun
 */
function styledText(text, size = 28, bold = false, underline = false) {
  return new TextRun({
    text,
    size, // 28 = 14pt, 36 = 18pt, 24 = 12pt
    font: 'Times New Roman',
    bold,
    underline: underline ? 'single' : undefined,
  });
}

export async function generateDocx(report) {
  const sections = Array.isArray(report.sections) ? report.sections : [];
  const authors = Array.isArray(report.authors) ? report.authors : [];

  const children = [];

  // --- Заголовок: 18pt, жирный, по центру ---
  children.push(
    new Paragraph({
      children: [styledText(report.title, 36, true)],
      alignment: AlignmentType.CENTER,
      spacing: { after: 200 },
    })
  );

  // --- Подзаголовок ---
  if (report.subtitle) {
    children.push(
      new Paragraph({
        text: report.subtitle,
        size: 28,
        font: 'Times New Roman',
        alignment: AlignmentType.CENTER,
        spacing: { after: 200 },
      })
    );
  }

  // --- Методы, Цель, Результаты ---
  children.push(
    new Paragraph({
      children: [
        styledText("Методы исследования: ", 28, false, true),
        styledText(report.methods, 28),
      ],
      spacing: { after: 160 },
    }),
    new Paragraph({
      children: [
        styledText("Цель: ", 28, false, true),
        styledText(report.goal, 28),
      ],
      spacing: { after: 160 },
    }),
    new Paragraph({
      children: [styledText("Результаты:", 28, false, true), styledText(report.result, 28)],
      spacing: { after: 200 },
    })
  );

  // --- Разделы: заголовок → картинки → заключение ---
  for (const [idx, section] of sections.entries()) {
    // Название раздела: 1. Название
    if (section.title) {
      children.push(
        new Paragraph({
          children: [styledText(`${idx + 1}. ${section.title}`, 28, true)],
          spacing: { before: 200, after: 160 },
        })
      );
    }

    // Картинки — друг под другом
    if (Array.isArray(section.images) && section.images.length > 0) {
      for (const [imgIdx, img] of section.images.entries()) {
        const imageData = await getImageData(img.path);
        if (imageData) {
          children.push(
            new Paragraph({
              children: [
                new ImageRun({
                  data: imageData,
                  transformation: { width: 500, height: 350 },
                }),
              ],
              alignment: AlignmentType.CENTER,
              spacing: { after: 80 },
            })
          );
        }

        // Подпись: Рис. 1.1 — Описание
        children.push(
          new Paragraph({
            children: [styledText(`Рис. ${idx + 1}.${imgIdx + 1} — ${img.caption}`, 24)],
            italics: true,
            alignment: AlignmentType.CENTER,
            spacing: { after: 160 },
          })
        );
      }
    }

    // Заключение раздела
    if (section.conclusion) {
      children.push(
        new Paragraph({
          children: [
            styledText("Заключение: ", 28, false, true),
            styledText(section.conclusion, 28),
          ],
          spacing: { after: 200 },
        })
      );
    }
  }


  // --- Участники ---
  children.push(
    new Paragraph({
      children: [styledText("Исследование выполнено в лаборатории индикации и ультраструктурного анализа микроорганизмов НИЦЭМ им. Н.Ф. Гамалеи.", 24, true)],
      spacing: { after: 160 },
    }),
    new Paragraph({
      children: [styledText("В работе принимали участие:", 24, true)],
      spacing: { after: 160 },
    })
  );

  // ✅ Сотрудники пронумерованы (единственное изменение)
  for (let i = 0; i < authors.length; i++) {
    const a = authors[i];
    children.push(
      new Paragraph({
        children: [styledText(`${i + 1}. ${a.fullName} – ${a.degree ? a.degree + ', ' : ''}${a.position}`, 24, true)],
        spacing: { after: 160 },
      })
    );
  }

  // --- Подпись ---
  children.push(
    new Paragraph({
      children: [styledText("Заведующий лабораторией индикации и ультраструктурного анализа микроорганизмов", 24, true)],
      spacing: { after: 80 },
    }),
    new Paragraph({
      children: [styledText("В. Г. Жуховицкий", 24, true)],
      spacing: { after: 80 },
    }),
    new Paragraph({
      children: [styledText("28 ноября 2024 года", 24, true)],
    })
  );

  // --- Создание документа ---
  const doc = new Document({
    sections: [{ properties: {}, children }],
    styles: {
      default: {
        document: {
          run: { font: 'Times New Roman', size: 22 }, // 11pt базовый
        },
      },
    },
  });

  try {
    const blob = await Packer.toBlob(doc);
    saveAs(blob, `Отчёт_${report.date}.docx`);
  } catch (err) {
    console.error('Ошибка генерации .docx', err);
    alert('Ошибка при создании файла');
  }
}